// AppleMind (the KB answer model) behind the portal.
//
// The answer model cannot run on Heroku: its index is ~8.6 GB (slug cap 500 MB) and its writer
// is a local `claude -p`. It runs on the owner's Mac behind a tunnel; this route only FORWARDS.
//
//   APPLEMIND_URL   the tunnel address, e.g. https://xxxx.trycloudflare.com  (Heroku config var)
//
// Login: the Mac server checks the username/password itself. The page sends them in
// `x-applemind-auth` (base64 "user:pass"), which is turned into a Basic Authorization header
// here. Nothing is stored on Heroku. A 401 from the Mac is returned WITHOUT its
// WWW-Authenticate header, so the browser shows the page's own login box, not a native prompt.
//
// /api/ask and /api/write send the 200 header at once and then a space every few seconds until
// the JSON arrives (rag/serve.py `_post_streamed`). That stream is piped straight through, which
// is what keeps Heroku's 30 s first-byte / 55 s idle router timeouts from cutting a 70 s answer.
const express = require('express');
const https = require('https');
const http = require('http');

const router = express.Router();
const ALLOWED = new Set(['/api/ask', '/api/write', '/api/cancel', '/health']);

// A visitor may point the page at their OWN answer server (the Docker package): the page sends its
// tunnel address in `x-answer-server`. Only a Cloudflare quick-tunnel address is accepted, so this
// route can never be used to reach any other host.
const OWN_SERVER = /^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/;

function forward(req, res, upstreamPath, method) {
    const own = (req.get('x-answer-server') || '').trim().replace(/\/+$/, '').toLowerCase();
    if (own && !OWN_SERVER.test(own)) {
        return res.status(400).json({ error: 'The answer server address must look like https://xxxx.trycloudflare.com' });
    }
    const base = own || (process.env.APPLEMIND_URL || '').trim().replace(/\/+$/, '');
    if (!base) {
        return res.status(503).json({ error: 'The answer server is not connected.' });
    }
    if (!ALLOWED.has(upstreamPath)) return res.status(404).json({ error: 'not found' });

    const target = new URL(base + upstreamPath);
    const body = method === 'POST' ? Buffer.from(JSON.stringify(req.body || {})) : null;
    const headers = { accept: 'application/json' };
    const auth = (req.get('x-applemind-auth') || '').trim();
    if (auth) headers.authorization = 'Basic ' + auth;
    const rid = (req.get('x-request-id') || '').trim();
    if (rid) headers['x-request-id'] = rid.slice(0, 64);
    // The asker's own model key and model choice (Settings in the Ask window). Passed straight through to
    // the answer server for this request only; never logged or stored here.
    for (const h of ['x-openai-key', 'x-anthropic-key', 'x-deepseek-key', 'x-answer-provider', 'x-answer-model']) {
        const v = (req.get(h) || '').trim();
        if (v && v.length <= 300) headers[h] = v;
    }
    if (body) {
        headers['content-type'] = 'application/json';
        headers['content-length'] = body.length;
    }

    const lib = target.protocol === 'http:' ? http : https;
    const up = lib.request(target, { method, headers, timeout: 15 * 60 * 1000 }, (ur) => {
        const out = {
            'content-type': ur.headers['content-type'] || 'application/json; charset=utf-8',
            'cache-control': 'no-store',
        };
        // A tunnel whose Mac end is down answers with an HTML error page; say so plainly.
        if (ur.statusCode >= 500 && !String(out['content-type']).includes('json')) {
            ur.resume();
            return res.status(502).json({ error: 'The answer server is offline.' });
        }
        res.writeHead(ur.statusCode, out);
        res.flushHeaders();
        ur.pipe(res);
    });
    up.on('timeout', () => up.destroy(new Error('timeout')));
    up.on('error', (err) => {
        if (!res.headersSent) res.status(502).json({ error: 'The answer server is unreachable: ' + (err.code || err.message) });
        else res.end();
    });
    // The asker closed the tab: drop the upstream too, so the Mac stops spending model calls.
    res.on('close', () => { if (!res.writableEnded) up.destroy(); });
    if (body) up.write(body);
    up.end();
}

router.get('/health', (req, res) => forward(req, res, '/health', 'GET'));
router.post('/ask', (req, res) => forward(req, res, '/api/ask', 'POST'));
router.post('/write', (req, res) => forward(req, res, '/api/write', 'POST'));
router.post('/cancel', (req, res) => forward(req, res, '/api/cancel', 'POST'));

module.exports = router;

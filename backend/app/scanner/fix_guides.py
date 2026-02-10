"""Framework-specific fix guides for all scanner check categories.

Maps (category, framework) to {"file": "filename", "code": "fix code"}.
"""

FIX_GUIDES: dict[tuple[str, str], dict[str, str]] = {
    # -------------------------------------------------------------------------
    # Security Headers
    # -------------------------------------------------------------------------
    ("Security Headers", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          {
            key: 'Content-Security-Policy',
            value: "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'",
          },
          {
            key: 'Strict-Transport-Security',
            value: 'max-age=63072000; includeSubDomains; preload',
          },
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff',
          },
          {
            key: 'X-Frame-Options',
            value: 'DENY',
          },
          {
            key: 'Referrer-Policy',
            value: 'strict-origin-when-cross-origin',
          },
          {
            key: 'Permissions-Policy',
            value: 'camera=(), microphone=(), geolocation=()',
          },
        ],
      },
    ];
  },
};

module.exports = nextConfig;""",
    },
    ("Security Headers", "express"): {
        "file": "app.js",
        "code": """\
const helmet = require('helmet');

// npm install helmet
app.use(helmet());

// Or configure individually:
app.use(helmet.contentSecurityPolicy({
  directives: {
    defaultSrc: ["'self'"],
    scriptSrc: ["'self'"],
    styleSrc: ["'self'", "'unsafe-inline'"],
    imgSrc: ["'self'", "data:"],
    connectSrc: ["'self'"],
    frameAncestors: ["'none'"],
  },
}));
app.use(helmet.hsts({ maxAge: 63072000, includeSubDomains: true, preload: true }));
app.use(helmet.referrerPolicy({ policy: 'strict-origin-when-cross-origin' }));""",
    },
    ("Security Headers", "django"): {
        "file": "settings.py",
        "code": """\
# Add to MIDDLEWARE:
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # ... other middleware
]

# Security headers
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 63072000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# CSP via django-csp (pip install django-csp)
CSP_DEFAULT_SRC = ("'self'",)
CSP_SCRIPT_SRC = ("'self'",)
CSP_STYLE_SRC = ("'self'", "'unsafe-inline'")
CSP_IMG_SRC = ("'self'", "data:")
CSP_FRAME_ANCESTORS = ("'none'",)""",
    },
    ("Security Headers", "flask"): {
        "file": "app.py",
        "code": """\
from flask_talisman import Talisman

# pip install flask-talisman
csp = {
    'default-src': "'self'",
    'script-src': "'self'",
    'style-src': "'self' 'unsafe-inline'",
    'img-src': "'self' data:",
    'frame-ancestors': "'none'",
}

Talisman(
    app,
    content_security_policy=csp,
    strict_transport_security=True,
    strict_transport_security_max_age=63072000,
    strict_transport_security_include_subdomains=True,
    strict_transport_security_preload=True,
    referrer_policy='strict-origin-when-cross-origin',
    permissions_policy='camera=(), microphone=(), geolocation=()',
)""",
    },
    ("Security Headers", "rails"): {
        "file": "config/application.rb",
        "code": """\
# config/application.rb
module YourApp
  class Application < Rails::Application
    config.action_dispatch.default_headers = {
      'X-Frame-Options' => 'DENY',
      'X-Content-Type-Options' => 'nosniff',
      'Referrer-Policy' => 'strict-origin-when-cross-origin',
      'Permissions-Policy' => 'camera=(), microphone=(), geolocation=()',
      'Strict-Transport-Security' => 'max-age=63072000; includeSubDomains; preload',
    }
  end
end

# For CSP, add to Gemfile: gem 'secure_headers'
# config/initializers/secure_headers.rb
SecureHeaders::Configuration.default do |config|
  config.csp = {
    default_src: %w('self'),
    script_src: %w('self'),
    style_src: %w('self' 'unsafe-inline'),
    img_src: %w('self' data:),
    frame_ancestors: %w('none'),
  }
end""",
    },
    ("Security Headers", "laravel"): {
        "file": "app/Http/Middleware/SecurityHeaders.php",
        "code": """\
<?php
// Create middleware: php artisan make:middleware SecurityHeaders

namespace App\\Http\\Middleware;

use Closure;
use Illuminate\\Http\\Request;

class SecurityHeaders
{
    public function handle(Request $request, Closure $next)
    {
        $response = $next($request);
        $response->headers->set('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'");
        $response->headers->set('Strict-Transport-Security', 'max-age=63072000; includeSubDomains; preload');
        $response->headers->set('X-Content-Type-Options', 'nosniff');
        $response->headers->set('X-Frame-Options', 'DENY');
        $response->headers->set('Referrer-Policy', 'strict-origin-when-cross-origin');
        $response->headers->set('Permissions-Policy', 'camera=(), microphone=(), geolocation=()');
        return $response;
    }
}

// Register in app/Http/Kernel.php under $middleware:
// \\App\\Http\\Middleware\\SecurityHeaders::class,""",
    },
    ("Security Headers", "wordpress"): {
        "file": ".htaccess",
        "code": """\
# Add to your .htaccess file
<IfModule mod_headers.c>
    Header always set Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'"
    Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"
    Header always set X-Content-Type-Options "nosniff"
    Header always set X-Frame-Options "DENY"
    Header always set Referrer-Policy "strict-origin-when-cross-origin"
    Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
</IfModule>""",
    },
    ("Security Headers", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: add inside your server block
add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'" always;
add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;

# Apache: add to .htaccess or httpd.conf
# Header always set Content-Security-Policy "default-src 'self'"
# Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"
# Header always set X-Content-Type-Options "nosniff"
# Header always set X-Frame-Options "DENY"
# Header always set Referrer-Policy "strict-origin-when-cross-origin"
# Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()" """,
    },
    # -------------------------------------------------------------------------
    # TLS/SSL
    # -------------------------------------------------------------------------
    ("TLS/SSL", "nextjs"): {
        "file": "server.js",
        "code": """\
// Next.js with custom HTTPS server
const { createServer } = require('https');
const { parse } = require('url');
const next = require('next');
const fs = require('fs');

const app = next({ dev: false });
const handle = app.getRequestHandler();

const httpsOptions = {
  key: fs.readFileSync('/path/to/privkey.pem'),
  cert: fs.readFileSync('/path/to/fullchain.pem'),
  minVersion: 'TLSv1.2',  // Disable TLS 1.0 and 1.1
};

app.prepare().then(() => {
  createServer(httpsOptions, (req, res) => {
    handle(req, res, parse(req.url, true));
  }).listen(443);
});

// For Vercel/hosting: HTTPS is automatic.
// For self-hosted: use Let's Encrypt (certbot).""",
    },
    ("TLS/SSL", "express"): {
        "file": "server.js",
        "code": """\
const https = require('https');
const fs = require('fs');
const express = require('express');

const app = express();

const options = {
  key: fs.readFileSync('/path/to/privkey.pem'),
  cert: fs.readFileSync('/path/to/fullchain.pem'),
  minVersion: 'TLSv1.2',
  ciphers: 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384',
};

https.createServer(options, app).listen(443);

// Redirect HTTP to HTTPS:
const http = require('http');
http.createServer((req, res) => {
  res.writeHead(301, { Location: `https://${req.headers.host}${req.url}` });
  res.end();
}).listen(80);""",
    },
    ("TLS/SSL", "django"): {
        "file": "settings.py",
        "code": """\
# Force HTTPS
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# TLS is configured at the web server level (Nginx/Apache/Gunicorn)
# Nginx example:
# ssl_protocols TLSv1.2 TLSv1.3;
# ssl_ciphers ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
# ssl_prefer_server_ciphers on;

# Use certbot for free TLS certs:
# sudo certbot --nginx -d yourdomain.com""",
    },
    ("TLS/SSL", "flask"): {
        "file": "app.py",
        "code": """\
# Use a production WSGI server with TLS (gunicorn example):
# gunicorn --certfile cert.pem --keyfile key.pem --bind 0.0.0.0:443 app:app

# Or behind Nginx reverse proxy with TLS:
# Nginx config:
# ssl_protocols TLSv1.2 TLSv1.3;
# ssl_ciphers ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;

# Force HTTPS redirects in Flask:
from flask_talisman import Talisman
Talisman(app, force_https=True)""",
    },
    ("TLS/SSL", "rails"): {
        "file": "config/environments/production.rb",
        "code": """\
Rails.application.configure do
  # Force all access to the app over SSL
  config.force_ssl = true
  config.ssl_options = { hsts: { subdomains: true, preload: true, expires: 63072000 } }
end

# Nginx TLS config:
# ssl_protocols TLSv1.2 TLSv1.3;
# ssl_ciphers ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
# ssl_prefer_server_ciphers on;""",
    },
    ("TLS/SSL", "laravel"): {
        "file": "app/Providers/AppServiceProvider.php",
        "code": """\
<?php
// Force HTTPS in production
use Illuminate\\Support\\Facades\\URL;

public function boot()
{
    if (config('app.env') === 'production') {
        URL::forceScheme('https');
    }
}

// .env
APP_URL=https://yourdomain.com

// Also add ForceHttps middleware or use TrustProxies.
// TLS is configured at Nginx/Apache level:
// ssl_protocols TLSv1.2 TLSv1.3;""",
    },
    ("TLS/SSL", "wordpress"): {
        "file": "wp-config.php",
        "code": """\
// Force HTTPS in WordPress
define('FORCE_SSL_ADMIN', true);

// Update site URLs to https in wp-config.php:
define('WP_HOME', 'https://yourdomain.com');
define('WP_SITEURL', 'https://yourdomain.com');

// .htaccess redirect HTTP to HTTPS:
// RewriteEngine On
// RewriteCond %{HTTPS} off
// RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

// Use Let's Encrypt for free TLS:
// sudo certbot --apache -d yourdomain.com""",
    },
    ("TLS/SSL", "unknown"): {
        "file": "nginx.conf",
        "code": """\
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$host$request_uri;
}

# Get a free cert: sudo certbot --nginx -d yourdomain.com""",
    },
    # -------------------------------------------------------------------------
    # CORS
    # -------------------------------------------------------------------------
    ("CORS", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    return [
      {
        source: '/api/:path*',
        headers: [
          { key: 'Access-Control-Allow-Origin', value: 'https://yourdomain.com' },
          { key: 'Access-Control-Allow-Methods', value: 'GET, POST, OPTIONS' },
          { key: 'Access-Control-Allow-Headers', value: 'Content-Type, Authorization' },
        ],
      },
    ];
  },
};

module.exports = nextConfig;""",
    },
    ("CORS", "express"): {
        "file": "app.js",
        "code": """\
const cors = require('cors');

// npm install cors
app.use(cors({
  origin: 'https://yourdomain.com',  // Never use '*' with credentials
  methods: ['GET', 'POST', 'PUT', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization'],
  credentials: true,
  maxAge: 86400,
}));""",
    },
    ("CORS", "django"): {
        "file": "settings.py",
        "code": """\
# pip install django-cors-headers
INSTALLED_APPS = [
    'corsheaders',
    # ...
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    # ... (place before CommonMiddleware)
]

# Whitelist specific origins (never use CORS_ALLOW_ALL_ORIGINS = True)
CORS_ALLOWED_ORIGINS = [
    'https://yourdomain.com',
    'https://app.yourdomain.com',
]
CORS_ALLOW_CREDENTIALS = True""",
    },
    ("CORS", "flask"): {
        "file": "app.py",
        "code": """\
from flask_cors import CORS

# pip install flask-cors
CORS(app, resources={
    r'/api/*': {
        'origins': ['https://yourdomain.com'],
        'methods': ['GET', 'POST', 'PUT', 'DELETE'],
        'allow_headers': ['Content-Type', 'Authorization'],
        'supports_credentials': True,
    }
})""",
    },
    ("CORS", "rails"): {
        "file": "config/initializers/cors.rb",
        "code": """\
# Gemfile: gem 'rack-cors'
Rails.application.config.middleware.insert_before 0, Rack::Cors do
  allow do
    origins 'https://yourdomain.com'
    resource '/api/*',
      headers: :any,
      methods: [:get, :post, :put, :patch, :delete, :options],
      credentials: true,
      max_age: 86400
  end
end""",
    },
    ("CORS", "laravel"): {
        "file": "config/cors.php",
        "code": """\
<?php
// config/cors.php
return [
    'paths' => ['api/*'],
    'allowed_methods' => ['GET', 'POST', 'PUT', 'DELETE'],
    'allowed_origins' => ['https://yourdomain.com'],  // Never use ['*']
    'allowed_headers' => ['Content-Type', 'Authorization'],
    'supports_credentials' => true,
    'max_age' => 86400,
];""",
    },
    ("CORS", "wordpress"): {
        "file": ".htaccess",
        "code": """\
# Add to .htaccess
<IfModule mod_headers.c>
    SetEnvIf Origin "^https://yourdomain\\.com$" ORIGIN=$0
    Header always set Access-Control-Allow-Origin "%{ORIGIN}e" env=ORIGIN
    Header always set Access-Control-Allow-Methods "GET, POST, OPTIONS"
    Header always set Access-Control-Allow-Headers "Content-Type, Authorization"
</IfModule>""",
    },
    ("CORS", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx CORS configuration
location /api/ {
    if ($http_origin ~* "^https://yourdomain\\.com$") {
        add_header 'Access-Control-Allow-Origin' '$http_origin' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, PUT, DELETE, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Content-Type, Authorization' always;
        add_header 'Access-Control-Allow-Credentials' 'true' always;
    }
    if ($request_method = 'OPTIONS') {
        return 204;
    }
}""",
    },
    # -------------------------------------------------------------------------
    # Cookie Security
    # -------------------------------------------------------------------------
    ("Cookie Security", "nextjs"): {
        "file": "pages/api/login.js (or app/api/login/route.ts)",
        "code": """\
// Next.js API route - set secure cookies
import { cookies } from 'next/headers';

export async function POST(request) {
  const cookieStore = await cookies();
  cookieStore.set('session', token, {
    httpOnly: true,
    secure: true,
    sameSite: 'strict',
    maxAge: 60 * 60 * 24, // 1 day
    path: '/',
  });
}""",
    },
    ("Cookie Security", "express"): {
        "file": "app.js",
        "code": """\
// Express cookie settings
res.cookie('session', token, {
  httpOnly: true,   // Prevents JavaScript access (XSS protection)
  secure: true,     // Only sent over HTTPS
  sameSite: 'strict', // Prevents CSRF
  maxAge: 86400000, // 1 day in milliseconds
  path: '/',
});

// For express-session:
const session = require('express-session');
app.use(session({
  secret: process.env.SESSION_SECRET,
  cookie: {
    httpOnly: true,
    secure: true,
    sameSite: 'strict',
    maxAge: 86400000,
  },
  resave: false,
  saveUninitialized: false,
}));""",
    },
    ("Cookie Security", "django"): {
        "file": "settings.py",
        "code": """\
# Django cookie security settings
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Strict'
SESSION_COOKIE_AGE = 86400  # 1 day

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Strict'""",
    },
    ("Cookie Security", "flask"): {
        "file": "app.py",
        "code": """\
# Flask cookie security settings
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Strict',
    PERMANENT_SESSION_LIFETIME=86400,
)

# When setting cookies manually:
response.set_cookie(
    'session', value=token,
    httponly=True, secure=True, samesite='Strict',
    max_age=86400,
)""",
    },
    ("Cookie Security", "rails"): {
        "file": "config/application.rb",
        "code": """\
# config/initializers/session_store.rb
Rails.application.config.session_store :cookie_store,
  key: '_myapp_session',
  secure: Rails.env.production?,
  httponly: true,
  same_site: :strict,
  expire_after: 1.day

# For individual cookies:
cookies[:session] = {
  value: token,
  httponly: true,
  secure: true,
  same_site: :strict,
  expires: 1.day.from_now,
}""",
    },
    ("Cookie Security", "laravel"): {
        "file": "config/session.php",
        "code": """\
<?php
// config/session.php
return [
    'secure' => env('SESSION_SECURE_COOKIE', true),
    'http_only' => true,
    'same_site' => 'strict',
    'lifetime' => 1440, // minutes
];

// .env
SESSION_SECURE_COOKIE=true""",
    },
    ("Cookie Security", "wordpress"): {
        "file": "wp-config.php",
        "code": """\
// Force secure cookies
define('COOKIE_DOMAIN', '.yourdomain.com');
@ini_set('session.cookie_httponly', true);
@ini_set('session.cookie_secure', true);
@ini_set('session.use_only_cookies', true);

// Or via .htaccess:
// Header always edit Set-Cookie (.*) "$1; HttpOnly; Secure; SameSite=Strict" """,
    },
    ("Cookie Security", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: add cookie flags via proxy
proxy_cookie_flags ~ httponly secure samesite=strict;

# Apache .htaccess:
# Header always edit Set-Cookie (.*) "$1; HttpOnly; Secure; SameSite=Strict"

# Or set cookies properly in your application code:
# Set-Cookie: session=abc123; HttpOnly; Secure; SameSite=Strict; Path=/""",
    },
    # -------------------------------------------------------------------------
    # Information Disclosure
    # -------------------------------------------------------------------------
    ("Information Disclosure", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  // Remove X-Powered-By header
  poweredByHeader: false,

  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'Server', value: '' },  // Override server header
        ],
      },
    ];
  },
};

module.exports = nextConfig;""",
    },
    ("Information Disclosure", "express"): {
        "file": "app.js",
        "code": """\
// Remove X-Powered-By header
app.disable('x-powered-by');

// Or use helmet which does this automatically:
const helmet = require('helmet');
app.use(helmet.hidePoweredBy());""",
    },
    ("Information Disclosure", "django"): {
        "file": "settings.py",
        "code": """\
# Django does not send X-Powered-By by default.
# Configure your web server (Nginx/Apache) to hide Server header:

# Nginx: add to server block
# server_tokens off;

# Apache:
# ServerTokens Prod
# ServerSignature Off""",
    },
    ("Information Disclosure", "flask"): {
        "file": "app.py",
        "code": """\
# Remove server header in Flask
@app.after_request
def remove_server_header(response):
    response.headers.pop('Server', None)
    response.headers.pop('X-Powered-By', None)
    return response

# Or configure via Gunicorn + Nginx with server_tokens off""",
    },
    ("Information Disclosure", "rails"): {
        "file": "config/application.rb",
        "code": """\
# Remove X-Powered-By and Server headers
config.action_dispatch.default_headers.merge!({
  'X-Powered-By' => nil,
})

# Configure Nginx:
# server_tokens off;
# proxy_hide_header X-Powered-By;""",
    },
    ("Information Disclosure", "laravel"): {
        "file": "app/Http/Middleware/SecurityHeaders.php",
        "code": """\
<?php
// Remove revealing headers
public function handle(Request $request, Closure $next)
{
    $response = $next($request);
    $response->headers->remove('X-Powered-By');
    $response->headers->set('Server', '');
    return $response;
}

// Also in php.ini: expose_php = Off""",
    },
    ("Information Disclosure", "wordpress"): {
        "file": "functions.php",
        "code": """\
<?php
// Remove WordPress version from headers and HTML
remove_action('wp_head', 'wp_generator');

// Remove X-Powered-By PHP header (php.ini):
// expose_php = Off

// .htaccess:
// Header unset X-Powered-By
// Header unset Server
// ServerTokens Prod
// ServerSignature Off""",
    },
    ("Information Disclosure", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: hide server version info
server_tokens off;
proxy_hide_header X-Powered-By;
proxy_hide_header Server;

# Apache (.htaccess or httpd.conf):
# ServerTokens Prod
# ServerSignature Off
# Header unset X-Powered-By
# Header unset Server""",
    },
    # -------------------------------------------------------------------------
    # Sensitive Paths
    # -------------------------------------------------------------------------
    ("Sensitive Paths", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    return [
      // Block sensitive paths
      { source: '/.git/:path*', destination: '/404' },
      { source: '/.env', destination: '/404' },
    ];
  },
};

// For Vercel: add vercel.json
// { "rewrites": [{ "source": "/.git/(.*)", "destination": "/404" }] }

// Best practice: ensure .git and .env are not in your deployment bundle.""",
    },
    ("Sensitive Paths", "express"): {
        "file": "app.js",
        "code": """\
// Block access to sensitive paths
app.use((req, res, next) => {
  const blocked = ['/.git', '/.env', '/.DS_Store', '/server-status', '/phpinfo'];
  if (blocked.some(path => req.path.startsWith(path))) {
    return res.status(404).send('Not Found');
  }
  next();
});

// Ensure .env and .git are NOT served by express.static:
// app.use(express.static('public')); // only serve the public/ directory""",
    },
    ("Sensitive Paths", "django"): {
        "file": "nginx.conf (or urls.py)",
        "code": """\
# Best handled at web server level. Nginx:
location ~ /\\.(git|env|DS_Store) {
    deny all;
    return 404;
}

location /server-status {
    deny all;
}

# Ensure DEBUG = False in production
# DEBUG = False""",
    },
    ("Sensitive Paths", "flask"): {
        "file": "nginx.conf (or app.py)",
        "code": """\
# Nginx (recommended):
location ~ /\\.(git|env|DS_Store) {
    deny all;
    return 404;
}

# Flask middleware approach:
@app.before_request
def block_sensitive_paths():
    blocked = ['/.git', '/.env', '/.DS_Store', '/server-status']
    if any(request.path.startswith(p) for p in blocked):
        abort(404)""",
    },
    ("Sensitive Paths", "rails"): {
        "file": "config/routes.rb",
        "code": """\
# Block at Nginx level (recommended):
# location ~ /\\.(git|env|DS_Store) { deny all; return 404; }

# Rails does not serve .git or .env by default from public/,
# but ensure your deployment does not include them.
# Add to .gitignore and verify your Dockerfile COPY commands.""",
    },
    ("Sensitive Paths", "laravel"): {
        "file": ".htaccess (or nginx.conf)",
        "code": """\
# Apache .htaccess (Laravel ships with this partially):
<FilesMatch "^\\.(env|git)">
    Order allow,deny
    Deny from all
</FilesMatch>

# Nginx:
location ~ /\\.(env|git) {
    deny all;
    return 404;
}

# Ensure public/ is the web root (not the project root).""",
    },
    ("Sensitive Paths", "wordpress"): {
        "file": ".htaccess",
        "code": """\
# Block sensitive files and directories
<FilesMatch "^\\.(git|env|DS_Store)">
    Order allow,deny
    Deny from all
</FilesMatch>

# Block wp-config.php direct access
<Files wp-config.php>
    Order allow,deny
    Deny from all
</Files>

# Restrict wp-admin access by IP (optional):
# <Files wp-login.php>
#     Order deny,allow
#     Deny from all
#     Allow from YOUR.IP.ADDRESS
# </Files>""",
    },
    ("Sensitive Paths", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: block access to sensitive files
location ~ /\\.(git|env|DS_Store|svn|hg) {
    deny all;
    return 404;
}

location ~ /phpinfo\\.php$ {
    deny all;
}

location /server-status {
    deny all;
}

# Apache .htaccess:
# <FilesMatch "^\\.(git|env|DS_Store)">
#     Order allow,deny
#     Deny from all
# </FilesMatch>""",
    },
    # -------------------------------------------------------------------------
    # HTTP Methods
    # -------------------------------------------------------------------------
    ("HTTP Methods", "nextjs"): {
        "file": "app/api/route.ts",
        "code": """\
// Next.js API routes only respond to methods you export handlers for.
// Only export the methods you need:
export async function GET(request: Request) {
  return Response.json({ status: 'ok' });
}

export async function POST(request: Request) {
  // handle POST
}

// Do NOT export PUT, DELETE, TRACE unless needed.
// Next.js automatically returns 405 for unhandled methods.""",
    },
    ("HTTP Methods", "express"): {
        "file": "app.js",
        "code": """\
// Disable TRACE method
app.use((req, res, next) => {
  if (req.method === 'TRACE') {
    return res.status(405).send('Method Not Allowed');
  }
  next();
});

// Only define routes for methods you need:
app.get('/api/data', handler);
app.post('/api/data', handler);
// Don't add app.put(), app.delete() unless needed""",
    },
    ("HTTP Methods", "django"): {
        "file": "views.py",
        "code": """\
# Django views only respond to decorated methods:
from django.views.decorators.http import require_http_methods

@require_http_methods(['GET', 'POST'])
def my_view(request):
    # Only GET and POST are allowed
    pass

# TRACE is blocked by Django by default.
# For class-based views, http_method_names controls allowed methods:
class MyView(View):
    http_method_names = ['get', 'post']""",
    },
    ("HTTP Methods", "flask"): {
        "file": "app.py",
        "code": """\
# Flask routes only respond to specified methods:
@app.route('/api/data', methods=['GET', 'POST'])
def data():
    pass  # Only GET and POST are handled

# Disable TRACE globally:
@app.before_request
def block_trace():
    if request.method == 'TRACE':
        abort(405)""",
    },
    ("HTTP Methods", "rails"): {
        "file": "config/routes.rb",
        "code": """\
# Rails only routes defined methods. Restrict to what you need:
Rails.application.routes.draw do
  resources :articles, only: [:index, :show, :create]
  # This only allows GET and POST, not PUT/DELETE
end

# Disable TRACE at Nginx level:
# if ($request_method = TRACE) { return 405; }""",
    },
    ("HTTP Methods", "laravel"): {
        "file": "routes/api.php",
        "code": """\
<?php
// Only define the methods you need:
Route::get('/data', [DataController::class, 'index']);
Route::post('/data', [DataController::class, 'store']);
// Don't add Route::put() or Route::delete() unless needed

// Block TRACE in Nginx:
// if ($request_method = TRACE) { return 405; }""",
    },
    ("HTTP Methods", "wordpress"): {
        "file": ".htaccess",
        "code": """\
# Block dangerous HTTP methods
<IfModule mod_rewrite.c>
    RewriteEngine On
    RewriteCond %{REQUEST_METHOD} ^(TRACE|DELETE|PUT|PATCH)$ [NC]
    RewriteRule .* - [F,L]
</IfModule>""",
    },
    ("HTTP Methods", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: only allow safe methods
if ($request_method !~ ^(GET|HEAD|POST|OPTIONS)$) {
    return 405;
}

# Apache .htaccess:
# <LimitExcept GET POST HEAD OPTIONS>
#     Order deny,allow
#     Deny from all
# </LimitExcept>""",
    },
    # -------------------------------------------------------------------------
    # Redirect
    # -------------------------------------------------------------------------
    ("Redirect", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async redirects() {
    return [
      {
        source: '/:path*',
        has: [{ type: 'header', key: 'x-forwarded-proto', value: 'http' }],
        destination: 'https://yourdomain.com/:path*',
        permanent: true,  // 301 redirect
      },
    ];
  },
};

// For Vercel: HTTPS is automatic.
// For self-hosted: configure at Nginx/load balancer level.""",
    },
    ("Redirect", "express"): {
        "file": "app.js",
        "code": """\
// Redirect HTTP to HTTPS
app.use((req, res, next) => {
  if (req.header('x-forwarded-proto') !== 'https' && req.hostname !== 'localhost') {
    return res.redirect(301, `https://${req.hostname}${req.url}`);
  }
  next();
});""",
    },
    ("Redirect", "django"): {
        "file": "settings.py",
        "code": """\
# Redirect all HTTP to HTTPS
SECURE_SSL_REDIRECT = True

# If behind a proxy, tell Django to trust the X-Forwarded-Proto header:
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')""",
    },
    ("Redirect", "flask"): {
        "file": "app.py",
        "code": """\
from flask_talisman import Talisman

# pip install flask-talisman
Talisman(app, force_https=True)

# Or manually:
@app.before_request
def redirect_https():
    if request.headers.get('X-Forwarded-Proto', 'http') != 'https':
        url = request.url.replace('http://', 'https://', 1)
        return redirect(url, code=301)""",
    },
    ("Redirect", "rails"): {
        "file": "config/environments/production.rb",
        "code": """\
Rails.application.configure do
  config.force_ssl = true
end""",
    },
    ("Redirect", "laravel"): {
        "file": "app/Providers/AppServiceProvider.php",
        "code": """\
<?php
use Illuminate\\Support\\Facades\\URL;

public function boot()
{
    if (config('app.env') === 'production') {
        URL::forceScheme('https');
    }
}

// Or add ForceHttps middleware:
// Route::middleware('force.https')->group(function () { ... });""",
    },
    ("Redirect", "wordpress"): {
        "file": ".htaccess",
        "code": """\
# Redirect HTTP to HTTPS
<IfModule mod_rewrite.c>
    RewriteEngine On
    RewriteCond %{HTTPS} off
    RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
</IfModule>""",
    },
    ("Redirect", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx: redirect all HTTP to HTTPS with 301
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$host$request_uri;
}

# Apache .htaccess:
# RewriteEngine On
# RewriteCond %{HTTPS} off
# RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]""",
    },
    # -------------------------------------------------------------------------
    # DNS Security
    # -------------------------------------------------------------------------
    ("DNS Security", "nextjs"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# Add these DNS TXT records via your domain registrar or DNS provider:

# SPF — authorize your email senders
yourdomain.com  TXT  "v=spf1 include:_spf.google.com ~all"

# DMARC — enforce email authentication
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com; pct=100"

# If using Vercel for hosting, add Vercel's SPF include if sending email via Vercel.""",
    },
    ("DNS Security", "express"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# DNS security is configured at your domain registrar, not in app code.

# SPF record (authorize your mail servers):
yourdomain.com  TXT  "v=spf1 include:_spf.google.com -all"

# DMARC record (reject spoofed emails):
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=reject; rua=mailto:dmarc@yourdomain.com"

# If not sending email, use a strict policy:
yourdomain.com  TXT  "v=spf1 -all"
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=reject" """,
    },
    ("DNS Security", "django"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# SPF — authorize Django's email backend server:
yourdomain.com  TXT  "v=spf1 include:_spf.google.com include:sendgrid.net -all"

# DMARC — enforce and get reports:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com; pct=100"

# Django email config should match your SPF-authorized sender:
# EMAIL_HOST = 'smtp.sendgrid.net'
# DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com' """,
    },
    ("DNS Security", "flask"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# Configure at your DNS provider:

# SPF:
yourdomain.com  TXT  "v=spf1 include:_spf.google.com -all"

# DMARC:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com"

# If not sending email from this domain:
yourdomain.com  TXT  "v=spf1 -all"
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=reject" """,
    },
    ("DNS Security", "rails"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# SPF:
yourdomain.com  TXT  "v=spf1 include:_spf.google.com -all"

# DMARC:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com"

# Rails Action Mailer should use an SPF-authorized sender:
# config.action_mailer.smtp_settings = { address: 'smtp.sendgrid.net' }""",
    },
    ("DNS Security", "laravel"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# SPF:
yourdomain.com  TXT  "v=spf1 include:_spf.google.com -all"

# DMARC:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com"

# Laravel mail config (.env) should match SPF-authorized sender:
# MAIL_MAILER=smtp
# MAIL_HOST=smtp.sendgrid.net
# MAIL_FROM_ADDRESS=noreply@yourdomain.com""",
    },
    ("DNS Security", "wordpress"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# SPF (include your WordPress host + email provider):
yourdomain.com  TXT  "v=spf1 include:_spf.google.com include:your-host.com -all"

# DMARC:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com"

# WordPress sends email via wp_mail() — ensure your SMTP plugin
# uses an authorized sender (WP Mail SMTP plugin recommended).""",
    },
    ("DNS Security", "unknown"): {
        "file": "DNS TXT Records (via your domain registrar)",
        "code": """\
# Add these TXT records at your domain registrar:

# SPF — specify who can send email for your domain:
yourdomain.com  TXT  "v=spf1 include:_spf.google.com -all"
# Use -all (hard fail) to reject unauthorized senders.

# DMARC — tell receivers what to do with spoofed emails:
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=quarantine; rua=mailto:dmarc@yourdomain.com; pct=100"

# If your domain NEVER sends email:
yourdomain.com  TXT  "v=spf1 -all"
_dmarc.yourdomain.com  TXT  "v=DMARC1; p=reject" """,
    },
    # -------------------------------------------------------------------------
    # Clickjacking
    # -------------------------------------------------------------------------
    ("Clickjacking", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Frame-Options', value: 'DENY' },
          {
            key: 'Content-Security-Policy',
            value: "frame-ancestors 'none'",
          },
        ],
      },
    ];
  },
};

module.exports = nextConfig;""",
    },
    ("Clickjacking", "express"): {
        "file": "app.js",
        "code": """\
const helmet = require('helmet');

// helmet sets X-Frame-Options: DENY by default
app.use(helmet.frameguard({ action: 'deny' }));

// Or manually:
app.use((req, res, next) => {
  res.setHeader('X-Frame-Options', 'DENY');
  res.setHeader('Content-Security-Policy', "frame-ancestors 'none'");
  next();
});""",
    },
    ("Clickjacking", "django"): {
        "file": "settings.py",
        "code": """\
# Django has clickjacking protection built in:
MIDDLEWARE = [
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # ...
]

X_FRAME_OPTIONS = 'DENY'

# For CSP frame-ancestors, use django-csp:
# CSP_FRAME_ANCESTORS = ("'none'",)""",
    },
    ("Clickjacking", "flask"): {
        "file": "app.py",
        "code": """\
from flask_talisman import Talisman

Talisman(app, frame_options='DENY')

# Or manually:
@app.after_request
def set_frame_options(response):
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = "frame-ancestors 'none'"
    return response""",
    },
    ("Clickjacking", "rails"): {
        "file": "config/application.rb",
        "code": """\
# Rails sets X-Frame-Options: SAMEORIGIN by default.
# Change to DENY:
config.action_dispatch.default_headers['X-Frame-Options'] = 'DENY'""",
    },
    ("Clickjacking", "laravel"): {
        "file": "app/Http/Middleware/SecurityHeaders.php",
        "code": """\
<?php
public function handle(Request $request, Closure $next)
{
    $response = $next($request);
    $response->headers->set('X-Frame-Options', 'DENY');
    $response->headers->set('Content-Security-Policy', "frame-ancestors 'none'");
    return $response;
}""",
    },
    ("Clickjacking", "wordpress"): {
        "file": ".htaccess",
        "code": """\
<IfModule mod_headers.c>
    Header always set X-Frame-Options "DENY"
    Header always set Content-Security-Policy "frame-ancestors 'none'"
</IfModule>""",
    },
    ("Clickjacking", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx
add_header X-Frame-Options "DENY" always;
add_header Content-Security-Policy "frame-ancestors 'none'" always;

# Apache .htaccess:
# Header always set X-Frame-Options "DENY"
# Header always set Content-Security-Policy "frame-ancestors 'none'" """,
    },
    # -------------------------------------------------------------------------
    # Content-Type
    # -------------------------------------------------------------------------
    ("Content-Type", "nextjs"): {
        "file": "next.config.js",
        "code": """\
/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
        ],
      },
    ];
  },
};

module.exports = nextConfig;

// Next.js automatically sets Content-Type with charset for HTML responses.""",
    },
    ("Content-Type", "express"): {
        "file": "app.js",
        "code": """\
const helmet = require('helmet');

// helmet sets X-Content-Type-Options: nosniff
app.use(helmet.noSniff());

// Ensure charset is set for HTML responses:
app.use((req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  next();
});

// Express sets Content-Type automatically for res.json() and res.send().""",
    },
    ("Content-Type", "django"): {
        "file": "settings.py",
        "code": """\
# Django sets X-Content-Type-Options: nosniff by default with SecurityMiddleware
SECURE_CONTENT_TYPE_NOSNIFF = True

# Ensure SecurityMiddleware is in MIDDLEWARE:
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # ...
]""",
    },
    ("Content-Type", "flask"): {
        "file": "app.py",
        "code": """\
@app.after_request
def set_content_type_options(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    # Ensure charset for HTML responses
    if 'text/html' in response.content_type and 'charset' not in response.content_type:
        response.content_type = 'text/html; charset=utf-8'
    return response

# Or use flask-talisman which handles this automatically.""",
    },
    ("Content-Type", "rails"): {
        "file": "config/application.rb",
        "code": """\
# Rails sets X-Content-Type-Options: nosniff by default.
# Verify in config/application.rb:
config.action_dispatch.default_headers['X-Content-Type-Options'] = 'nosniff'""",
    },
    ("Content-Type", "laravel"): {
        "file": "app/Http/Middleware/SecurityHeaders.php",
        "code": """\
<?php
public function handle(Request $request, Closure $next)
{
    $response = $next($request);
    $response->headers->set('X-Content-Type-Options', 'nosniff');
    return $response;
}""",
    },
    ("Content-Type", "wordpress"): {
        "file": ".htaccess",
        "code": """\
<IfModule mod_headers.c>
    Header always set X-Content-Type-Options "nosniff"
</IfModule>

# Also add charset to HTML responses:
AddDefaultCharset UTF-8""",
    },
    ("Content-Type", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx
add_header X-Content-Type-Options "nosniff" always;
charset utf-8;

# Apache .htaccess:
# Header always set X-Content-Type-Options "nosniff"
# AddDefaultCharset UTF-8""",
    },
    # -------------------------------------------------------------------------
    # Rate Limiting
    # -------------------------------------------------------------------------
    ("Rate Limiting", "nextjs"): {
        "file": "middleware.ts",
        "code": """\
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

// Simple in-memory rate limiter (use Redis for production)
const rateLimit = new Map<string, { count: number; resetTime: number }>();

export function middleware(request: NextRequest) {
  if (!request.nextUrl.pathname.startsWith('/api')) return;

  const ip = request.headers.get('x-forwarded-for') || 'unknown';
  const now = Date.now();
  const windowMs = 60_000; // 1 minute
  const maxRequests = 60;

  const entry = rateLimit.get(ip);
  if (!entry || now > entry.resetTime) {
    rateLimit.set(ip, { count: 1, resetTime: now + windowMs });
  } else if (entry.count >= maxRequests) {
    return NextResponse.json({ error: 'Too many requests' }, { status: 429 });
  } else {
    entry.count++;
  }
}

// For production, use Vercel's built-in rate limiting or Upstash Redis.
// npm install @upstash/ratelimit @upstash/redis""",
    },
    ("Rate Limiting", "express"): {
        "file": "app.js",
        "code": """\
const rateLimit = require('express-rate-limit');

// npm install express-rate-limit
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per window
  standardHeaders: true, // Return rate limit info in RateLimit-* headers
  legacyHeaders: false,
  message: { error: 'Too many requests, please try again later.' },
});

app.use('/api/', limiter);

// Stricter limit for auth endpoints:
const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 5,
});
app.use('/api/auth/', authLimiter);""",
    },
    ("Rate Limiting", "django"): {
        "file": "settings.py",
        "code": """\
# pip install django-ratelimit
# In views.py:
from django_ratelimit.decorators import ratelimit

@ratelimit(key='ip', rate='100/h', block=True)
def my_view(request):
    pass

# Or use Django REST Framework throttling:
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
    },
}""",
    },
    ("Rate Limiting", "flask"): {
        "file": "app.py",
        "code": """\
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# pip install Flask-Limiter
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=['100 per hour', '20 per minute'],
    storage_uri='redis://localhost:6379',  # Use Redis for production
)

@app.route('/api/data')
@limiter.limit('30 per minute')
def get_data():
    pass

@app.route('/api/auth/login', methods=['POST'])
@limiter.limit('5 per minute')
def login():
    pass""",
    },
    ("Rate Limiting", "rails"): {
        "file": "Gemfile + config/initializers/rack_attack.rb",
        "code": """\
# Gemfile
gem 'rack-attack'

# config/initializers/rack_attack.rb
class Rack::Attack
  # Limit all requests by IP (100 requests per minute)
  throttle('req/ip', limit: 100, period: 1.minute) do |req|
    req.ip
  end

  # Limit login attempts
  throttle('logins/ip', limit: 5, period: 15.minutes) do |req|
    req.ip if req.path == '/login' && req.post?
  end

  self.throttled_responder = lambda do |_request|
    [429, { 'Content-Type' => 'application/json' }, [{ error: 'Rate limit exceeded' }.to_json]]
  end
end""",
    },
    ("Rate Limiting", "laravel"): {
        "file": "routes/api.php",
        "code": """\
<?php
// Laravel has built-in rate limiting:
use Illuminate\\Support\\Facades\\Route;

Route::middleware('throttle:60,1')->group(function () {
    Route::get('/data', [DataController::class, 'index']);
});

// Custom rate limiter in AppServiceProvider:
use Illuminate\\Cache\\RateLimiting\\Limit;
use Illuminate\\Support\\Facades\\RateLimiter;

public function boot()
{
    RateLimiter::for('api', function ($request) {
        return Limit::perMinute(60)->by($request->ip());
    });

    RateLimiter::for('auth', function ($request) {
        return Limit::perMinute(5)->by($request->ip());
    });
}""",
    },
    ("Rate Limiting", "wordpress"): {
        "file": ".htaccess (or plugin)",
        "code": """\
# Option 1: Install a rate limiting plugin
# Recommended: Wordfence Security or Limit Login Attempts Reloaded

# Option 2: Apache mod_evasive
# <IfModule mod_evasive24.c>
#     DOSHashTableSize 3097
#     DOSPageCount 5
#     DOSSiteCount 50
#     DOSPageInterval 1
#     DOSSiteInterval 1
#     DOSBlockingPeriod 60
# </IfModule>

# Option 3: Rate limit wp-login.php at Nginx level:
# location = /wp-login.php {
#     limit_req zone=login burst=3 nodelay;
# }""",
    },
    ("Rate Limiting", "unknown"): {
        "file": "nginx.conf",
        "code": """\
# Nginx rate limiting
http {
    # Define a rate limit zone (10 requests per second per IP)
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;

    server {
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            limit_req_status 429;
        }

        location /login {
            limit_req zone=login burst=3 nodelay;
            limit_req_status 429;
        }
    }
}

# Apache: use mod_ratelimit or mod_evasive""",
    },
}


def get_fix_guide(category: str, framework: str) -> dict[str, str] | None:
    """Get framework-specific fix guide for a finding category."""
    return FIX_GUIDES.get((category, framework)) or FIX_GUIDES.get((category, "unknown"))

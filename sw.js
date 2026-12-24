// کتابخونهٔ من — service worker (آفلاین)
// برای آپدیتِ خودِ برنامه، فقط عدد SHELL رو یکی بالا ببر.
const SHELL = 'shell-v32';
const BOOKS = 'books';
const SHELL_FILES = ['./', './index.html', './fonts.css', './manifest.webmanifest', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => c.addAll(SHELL_FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(async keys => {
      // قالب فایل کتاب‌ها از نسخهٔ 26 و رمز عمومی از نسخهٔ 27 عوض شده؛ صفحهٔ بازِ قدیمی یه بار خودش تازه می‌شه
      const old = keys.some(k => k.startsWith('shell-') && +k.split('-v')[1] < 27);
      await Promise.all(keys.filter(k => k.startsWith('shell-') && k !== SHELL).map(k => caches.delete(k)));
      await self.clients.claim();
      if (old) for (const c of await self.clients.matchAll({ type: 'window' }))
        if (c.frameType === 'top-level' && !c.url.includes('/exams/')) c.navigate(c.url).catch(() => {});
    })
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const same = url.origin === location.origin;

  // نسخهٔ جدای آزمون‌ها برنامهٔ خودش رو داره
  if (same && url.pathname.startsWith(new URL('./exams/', location).pathname)) return;

  // فقط خودِ سایت و فونت‌ها؛ بقیه (مثل گیت‌هاب برای همگام‌سازی) همیشه مستقیم از اینترنت
  if (!same && !/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) return;

  // books.json رو خودِ صفحه موقع «بروزرسانی» مستقیم از اینترنت می‌گیره
  if (same && url.pathname.endsWith('/books.json')) return;

  // کتاب‌ها: اول از حافظهٔ گوشی
  if (same && url.pathname.includes('/books/')) {
    e.respondWith(caches.open(BOOKS).then(c => c.match(req)).then(m => m || fetch(req)));
    return;
  }

  // پوستهٔ برنامه و فونت: از حافظه، و پشتِ صحنه تازه می‌شه
  e.respondWith(caches.open(SHELL).then(async c => {
    const key = req.mode === 'navigate' ? './' : req;
    const hit = await c.match(key);
    const net = fetch(req).then(res => {
      if (res && (res.ok || res.type === 'opaque')) c.put(key, res.clone());
      return res;
    }).catch(() => hit || Response.error());
    return hit || net;
  }));
});

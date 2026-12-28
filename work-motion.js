// Observe content entering the viewport without changing scroll or anchor positions.
if ('IntersectionObserver' in window) {
  const seen = new WeakSet();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const item = entry.target;
      const initial = !seen.has(item);
      seen.add(item);
      if (!entry.isIntersecting) {
        item.classList.remove('is-arriving');
        continue;
      }
      if (initial) continue;
      item.classList.toggle('from-above', entry.boundingClientRect.top < 60);
      item.classList.add('is-arriving');
    }
  }, { rootMargin: '-60px 0px -16px' });

  const selectors = [
    '.work-group', '.resume-section', '.tool-preview', '.tool-card', '.design-card',
    '.resume-job', '.pair > .feature'
  ];
  document.querySelectorAll(selectors.join(',')).forEach(item => observer.observe(item));
}

const topLink = document.querySelector('.back-to-top');
function updateTopLink() {
  const scrollRange = document.documentElement.scrollHeight - window.innerHeight;
  topLink.hidden = window.scrollY < Math.min(180, scrollRange) || scrollRange <= 0;
  if (!topLink.hidden) {
    topLink.style.setProperty('--remaining', Math.max(0, 1 - window.scrollY / scrollRange));
  }
}
updateTopLink();
window.addEventListener('scroll', updateTopLink, { passive: true });
window.addEventListener('pageshow', updateTopLink);
window.addEventListener('resize', updateTopLink);
if ('ResizeObserver' in window) new ResizeObserver(updateTopLink).observe(document.body);

const contact = document.querySelector('#wechat-contact');
if (contact) {
  const copy = contact.querySelector('#copy-wechat');
  const account = contact.querySelector('#wechat-id');
  document.querySelector('#open-contact').addEventListener('click', () => {
    copy.textContent = '复制微信号';
    contact.showModal();
  });
  contact.addEventListener('click', event => {
    if (event.target !== contact) return;
    const rect = contact.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) contact.close();
  });
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(account.textContent);
      copy.textContent = '已复制';
    } catch {
      window.getSelection().selectAllChildren(account);
      copy.textContent = '请手动复制';
    }
  });
}

// Native downloads do not expose their final save location or completion status.
const downloadStatus = document.querySelector('#download-status');
let downloadTimer;
document.querySelectorAll('a[download]').forEach(link => {
  link.addEventListener('click', () => {
    clearTimeout(downloadTimer);
    downloadStatus.textContent = '已请求下载，请在浏览器下载记录中查看「' + link.download + '」';
    downloadTimer = setTimeout(() => { downloadStatus.textContent = ''; }, 5500);
  });
});

/* ========================================
   江 · 摄影 — Gallery Script
   ======================================== */

(function() {
  'use strict';

  // --- State ---
  let photos = [];
  let currentFilter = 'all';
  let currentIndex = 0;

  const galleryEl = document.getElementById('gallery');
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightbox-img');
  const lightboxTitle = document.getElementById('lightbox-title');
  const lightboxDate = document.getElementById('lightbox-date');
  const heroBg = document.getElementById('hero-bg');
  const heroQuote = document.getElementById('hero-quote');
  const heroMeta = document.getElementById('hero-meta');

  // --- Load Gallery Data ---
  async function loadGallery() {
    try {
      const res = await fetch('data/gallery.json');
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const data = await res.json();
      photos = data.photos || [];
      renderAll();
    } catch (e) {
      console.warn('画廊数据未找到，等待上传照片后自动生成。');
      galleryEl.innerHTML = `
        <div class="empty-state">
          <p>📷 还没有作品</p>
          <p class="hint">启动自动上传脚本，添加照片到作品集</p>
        </div>`;
    }
  }

  // --- Filter ---
  function getFiltered() {
    if (currentFilter === 'all') return photos;
    return photos.filter(p => p.tags && p.tags.includes(currentFilter));
  }

  // --- Render ---
  function renderAll() {
    renderGallery();
    renderHero();
    initFilters();
  }

  function renderGallery() {
    const filtered = getFiltered();
    if (filtered.length === 0) {
      galleryEl.innerHTML = `
        <div class="empty-state">
          <p>📷 暂无匹配的作品</p>
        </div>`;
      return;
    }

    // Sort by date descending
    filtered.sort((a, b) => new Date(b.date) - new Date(a.date));

    galleryEl.innerHTML = filtered.map((photo, i) => `
      <div class="gallery-item ${i === 0 && currentFilter === 'all' ? 'featured' : ''}"
           data-index="${photos.indexOf(photo)}" data-tags="${(photo.tags || []).join(',')}">
        <img src="${photo.thumbnail || photo.src}" alt="${photo.title || ''}" loading="lazy">
        <span class="tag-badge">${(photo.tags && photo.tags[0]) || '摄影'}</span>
        <div class="overlay">
          <span class="title">${photo.title || 'Untitled'}</span>
          <span class="date">${formatDate(photo.date)}</span>
        </div>
      </div>
    `).join('');

    // Click handlers
    document.querySelectorAll('.gallery-item').forEach(el => {
      el.addEventListener('click', () => {
        const idx = parseInt(el.dataset.index);
        openLightbox(idx);
      });
    });
  }

  function renderHero() {
    if (photos.length === 0) return;
    const heroPhoto = photos[0];
    heroBg.style.backgroundImage = `url(${heroPhoto.src})`;
    heroQuote.textContent = heroPhoto.title || '摄影 · 所见';
    heroMeta.textContent = formatDate(heroPhoto.date) + (heroPhoto.tags?.length ? ' · ' + heroPhoto.tags.join(' · ') : '');
  }

  // --- Filters ---
  function initFilters() {
    document.querySelectorAll('.filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentFilter = btn.dataset.filter;
        renderGallery();
      });
    });
  }

  // --- Lightbox ---
  function openLightbox(index) {
    currentIndex = index;
    const photo = photos[index];
    if (!photo) return;
    lightboxImg.src = photo.src;
    lightboxImg.alt = photo.title || '';
    lightboxTitle.textContent = photo.title || '';
    lightboxDate.textContent = formatDate(photo.date);
    lightbox.classList.add('open');
    document.body.style.overflow = 'hidden';
  }

  function closeLightbox() {
    lightbox.classList.remove('open');
    document.body.style.overflow = '';
  }

  function navigateLightbox(delta) {
    const filtered = getFiltered();
    const filteredIndices = filtered.map(p => photos.indexOf(p));
    const currentFilteredIdx = filteredIndices.indexOf(currentIndex);
    const nextFilteredIdx = (currentFilteredIdx + delta + filtered.length) % filtered.length;
    openLightbox(filteredIndices[nextFilteredIdx]);
  }

  // --- Event Listeners ---
  document.querySelector('.lightbox-close').addEventListener('click', closeLightbox);
  document.querySelector('.lightbox-prev').addEventListener('click', () => navigateLightbox(-1));
  document.querySelector('.lightbox-next').addEventListener('click', () => navigateLightbox(1));

  document.addEventListener('keydown', (e) => {
    if (!lightbox.classList.contains('open')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') navigateLightbox(-1);
    if (e.key === 'ArrowRight') navigateLightbox(1);
  });

  lightbox.addEventListener('click', (e) => {
    if (e.target === lightbox) closeLightbox();
  });

  // --- Helpers ---
  function formatDate(dateStr) {
    if (!dateStr) return '';
    try {
      const d = new Date(dateStr);
      const y = d.getFullYear();
      const m = String(d.getMonth() + 1).padStart(2, '0');
      const day = String(d.getDate()).padStart(2, '0');
      return `${y}.${m}.${day}`;
    } catch { return dateStr; }
  }

  // --- Init ---
  loadGallery();

})();

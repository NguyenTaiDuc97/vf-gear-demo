(function () {
  const cfg = window.STORE_CONFIG;
  const data = window.STORE_DATA;

  const state = {
    car: 'Tất cả xe',
    category: 'Tất cả',
    search: '',
    sort: 'featured',
    activeScentId: data.scents[0].id,
    cart: JSON.parse(localStorage.getItem('vf_cart') || '[]')
  };

  const formatVND = (n) => n.toLocaleString('vi-VN') + 'đ';

  function saveCart() {
    localStorage.setItem('vf_cart', JSON.stringify(state.cart));
  }

  function showToast(msg) {
    const t = document.getElementById('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('is-show');
    clearTimeout(window._toastId);
    window._toastId = setTimeout(() => t.classList.remove('is-show'), 2400);
  }

  function applyBranding() {
    const isHybrid = cfg.salesMode === 'hybrid';
    document.querySelectorAll('[data-brand-name]').forEach(el => el.textContent = cfg.brandName);
    document.querySelectorAll('[data-brand-short]').forEach(el => el.textContent = cfg.brandShort);
    document.querySelectorAll('[data-announcement]').forEach(el => el.textContent = cfg.announcement);
    document.querySelectorAll('[data-hotline]').forEach(el => el.textContent = cfg.hotlineDisplay);
    document.querySelectorAll('[data-tel-link]').forEach(el => el.href = `tel:${cfg.zaloPhone}`);
    document.querySelectorAll('[data-zalo-link]').forEach(el => el.href = `https://zalo.me/${cfg.zaloPhone}`);
    document.querySelectorAll('[data-fb-link]').forEach(el => el.href = cfg.facebookUrl);
    document.querySelectorAll('[data-tiktok-profile]').forEach(el => el.href = cfg.tiktokProfileUrl);
    document.querySelectorAll('[data-shopee-store]').forEach(el => el.href = cfg.shopeeStoreUrl);

    const cartBtn = document.getElementById('openCartBtn');
    if (cartBtn) cartBtn.style.display = isHybrid ? 'inline-flex' : 'none';
  }

  function buildAffiliateButtons(item) {
    const btns = [];
    if (item.shopeeUrl) {
      btns.push(`<a class="btn btn--shopee btn--sm" href="${item.shopeeUrl}" target="_blank" rel="sponsored noopener noreferrer">Mua Shopee ↗</a>`);
    }
    if (item.tiktokUrl) {
      btns.push(`<a class="btn btn--tiktok btn--sm" href="${item.tiktokUrl}" target="_blank" rel="sponsored noopener noreferrer">TikTok Shop ↗</a>`);
    }
    return btns;
  }

  function renderFilters() {
    const heroDock = document.getElementById('heroCarPills');
    heroDock.innerHTML = data.carModels.slice(1, 8).map(car => `
      <button type="button" class="dock-pill ${state.car === car ? 'is-active' : ''}" data-hero-car="${car}">${car}</button>
    `).join('');

    const carBar = document.getElementById('carFilterBar');
    carBar.innerHTML = `<span class="filter-label">Dòng xe:</span>` + data.carModels.map(car => `
      <button type="button" class="pill-btn ${state.car === car ? 'is-active' : ''}" data-car="${car}">${car}</button>
    `).join('');

    const catBar = document.getElementById('categoryFilterBar');
    catBar.innerHTML = `<span class="filter-label">Danh mục:</span>` + data.categories.map(cat => `
      <button type="button" class="chip ${state.category === cat ? 'is-active' : ''}" data-cat="${cat}">${cat}</button>
    `).join('');

    heroDock.querySelectorAll('[data-hero-car]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.car = btn.dataset.heroCar;
        renderFilters();
        renderProducts();
        document.getElementById('catalog').scrollIntoView({ behavior: 'smooth' });
      });
    });

    carBar.querySelectorAll('[data-car]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.car = btn.dataset.car;
        renderFilters();
        renderProducts();
      });
    });

    catBar.querySelectorAll('[data-cat]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.category = btn.dataset.cat;
        renderFilters();
        renderProducts();
      });
    });
  }

  function getFilteredProducts() {
    const q = state.search.trim().toLowerCase();
    let list = data.products.filter(p => {
      const okCar = state.car === 'Tất cả xe' || p.cars.includes(state.car);
      const okCat = state.category === 'Tất cả' ||
        (state.category === 'Hot TikTok Shop' ? Boolean(p.tiktokHot) : p.category === state.category);
      const okSearch = !q ||
        p.name.toLowerCase().includes(q) ||
        p.category.toLowerCase().includes(q) ||
        p.highlight.toLowerCase().includes(q) ||
        p.cars.some(c => c.toLowerCase().includes(q));
      return okCar && okCat && okSearch;
    });
    if (state.sort === 'price-asc') list = [...list].sort((a, b) => a.price - b.price);
    if (state.sort === 'price-desc') list = [...list].sort((a, b) => b.price - a.price);
    return list;
  }

  function renderProducts() {
    const list = getFilteredProducts();
    const grid = document.getElementById('productGrid');
    const isHybrid = cfg.salesMode === 'hybrid';
    const hasFilter = state.car !== 'Tất cả xe' || state.category !== 'Tất cả' || state.search.trim() !== '';

    document.getElementById('resultCount').textContent =
      `Hiển thị ${list.length} phụ kiện${state.car !== 'Tất cả xe' ? ' tương thích ' + state.car : ''}${state.category !== 'Tất cả' ? ' · ' + state.category : ''}`;
    document.getElementById('resetFilterBtn').style.display = hasFilter ? 'inline' : 'none';

    if (!list.length) {
      grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:44px 20px;background:var(--surface);border:1px solid var(--border);border-radius:16px;">
        <p style="margin:0 0 10px;font-weight:600;">Chưa tìm thấy phụ kiện khớp bộ lọc hiện tại.</p>
        <button type="button" id="emptyResetBtn" class="btn btn--outline btn--sm">Xem toàn bộ phụ kiện</button>
      </div>`;
      document.getElementById('emptyResetBtn').addEventListener('click', resetFilters);
      return;
    }

    grid.innerHTML = list.map(p => {
      const discount = Math.round((1 - p.price / p.oldPrice) * 100);
      const affiliateBtns = buildAffiliateButtons(p);
      return `
        <article class="product-card">
          <div class="product-card__media" data-qv="${p.id}">
            <img src="${p.image}" alt="${p.name}" width="800" height="800" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src='${p.fallbackImage || 'assets/images/hero-cabin.webp'}'" />
            <span class="badge badge--left">${p.badge}</span>
            <span class="badge badge--right">-${discount}%</span>
          </div>
          <div class="product-card__body">
            <div>
              <div class="product-card__meta">
                <span>${p.category}</span>
                <span><span class="rating-star">★ ${p.rating}</span> · Đã bán ${p.sold}</span>
              </div>
              <h3 class="product-card__title" data-qv="${p.id}">${p.name}</h3>
              <p class="product-card__highlight">${p.highlight}</p>
              <div class="car-tags">
                ${p.cars.slice(0, 4).map(c => `<span class="car-tag">${c}</span>`).join('')}
                ${p.cars.length > 4 ? `<span class="car-tag">+${p.cars.length - 4}</span>` : ''}
              </div>
            </div>
            <div class="price-box">
              <div class="price-row">
                <span class="price-now">${formatVND(p.price)}</span>
                <span class="price-old">${formatVND(p.oldPrice)}</span>
              </div>
              ${isHybrid ? `<button type="button" class="btn btn--primary btn--sm" style="width:100%;margin-top:10px;" data-add="${p.id}">Thêm vào giỏ hàng</button>` : ''}
              <div class="card-actions ${affiliateBtns.length === 1 ? 'card-actions--single' : ''}">
                ${affiliateBtns.join('')}
              </div>
            </div>
          </div>
        </article>
      `;
    }).join('');

    grid.querySelectorAll('[data-qv]').forEach(el => el.addEventListener('click', () => openQuickView(Number(el.dataset.qv))));
    grid.querySelectorAll('[data-add]').forEach(el => el.addEventListener('click', () => addToCart(Number(el.dataset.add))));
  }

  function renderScentExplorer() {
    const tabsEl = document.getElementById('scentTabs');
    const panelEl = document.getElementById('scentPanel');
    const active = data.scents.find(s => s.id === state.activeScentId) || data.scents[0];
    const btns = buildAffiliateButtons(active);

    tabsEl.innerHTML = data.scents.map(s => `
      <button type="button" class="scent-tab ${s.id === active.id ? 'is-active' : ''}" data-scent-id="${s.id}">
        ${s.name}
      </button>
    `).join('');

    panelEl.innerHTML = `
      <div class="scent-panel__tag">${active.tag} · Phù hợp: ${active.bestFor}</div>
      <h3>${active.name}</h3>
      <p>${active.desc}</p>
      <div class="scent-pyramid">
        <div class="pyramid-cell"><small>Hương đầu</small><strong>${active.top}</strong></div>
        <div class="pyramid-cell"><small>Hương giữa</small><strong>${active.heart}</strong></div>
        <div class="pyramid-cell"><small>Hương cuối</small><strong>${active.base}</strong></div>
      </div>
      <div class="card-actions ${btns.length === 1 ? 'card-actions--single' : ''}" style="margin-top:0;">
        ${btns.join('')}
      </div>
    `;

    tabsEl.querySelectorAll('[data-scent-id]').forEach(btn => {
      btn.addEventListener('click', () => {
        state.activeScentId = btn.dataset.scentId;
        renderScentExplorer();
      });
    });
  }

  function openQuickView(id) {
    const p = data.products.find(x => x.id === id);
    if (!p) return;
    const isHybrid = cfg.salesMode === 'hybrid';
    const btns = buildAffiliateButtons(p);

    document.getElementById('quickViewBody').innerHTML = `
      <div class="qv-grid">
        <img src="${p.image}" alt="${p.name}" width="800" height="800" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src='${p.fallbackImage || 'assets/images/hero-cabin.webp'}'" style="border-radius:14px;border:1px solid var(--border);aspect-ratio:1/1;object-fit:cover;" />
        <div style="display:flex;flex-direction:column;gap:12px;">
          <span style="font-size:12px;font-weight:700;color:#8c6d32;">${p.category} · ★ ${p.rating} (${p.reviews} đánh giá)</span>
          <h3 style="margin:0;font-size:19px;line-height:1.35;">${p.name}</h3>
          <div style="display:flex;align-items:baseline;gap:10px;">
            <strong style="font-size:23px;">${formatVND(p.price)}</strong>
            <span class="price-old">${formatVND(p.oldPrice)}</span>
          </div>
          <p style="margin:0;font-size:13.5px;color:var(--text-muted);">${p.desc}</p>
          <label style="font-size:13px;font-weight:600;">
            Phân loại phổ biến:
            <select id="qvVariant" class="select-sort" style="width:100%;margin-top:6px;">
              ${p.variants.map(v => `<option value="${v}">${v}</option>`).join('')}
            </select>
          </label>
          <div style="display:flex;flex-direction:column;gap:8px;margin-top:4px;">
            ${isHybrid ? `<button type="button" id="qvAddBtn" class="btn btn--primary">Thêm vào giỏ hàng</button>` : ''}
            <div class="card-actions ${btns.length === 1 ? 'card-actions--single' : ''}" style="margin-top:0;">
              ${btns.join('')}
            </div>
          </div>
        </div>
      </div>
    `;
    const addBtn = document.getElementById('qvAddBtn');
    if (addBtn) {
      addBtn.addEventListener('click', () => {
        addToCart(p.id, document.getElementById('qvVariant').value);
        closeOverlay('quickViewOverlay');
      });
    }
    openOverlay('quickViewOverlay');
  }

  function openGuide(guideId) {
    const g = data.guides.find(x => x.id === guideId);
    if (!g) return;
    const btns = buildAffiliateButtons(g);
    document.getElementById('guideModalTitle').textContent = `${g.tag} · ${g.readTime}`;
    document.getElementById('guideModalBody').innerHTML = `
      <h3 style="margin:0 0 14px;font-size:21px;line-height:1.35;">${g.title}</h3>
      <div class="article-body">${g.content}</div>
      <div style="margin-top:20px;padding-top:16px;border-top:1px solid var(--border);">
        <div style="font-size:13px;font-weight:700;margin-bottom:10px;">Tham khảo sản phẩm gợi ý trong bài viết:</div>
        <div class="card-actions ${btns.length === 1 ? 'card-actions--single' : ''}" style="margin-top:0;">
          ${btns.join('')}
        </div>
      </div>
    `;
    openOverlay('guideOverlay');
  }

  function addToCart(id, variant) {
    const p = data.products.find(x => x.id === id);
    if (!p) return;
    const v = variant || p.variants[0];
    const found = state.cart.find(i => i.id === id && i.variant === v);
    if (found) found.qty += 1;
    else state.cart.push({ id: p.id, name: p.name, price: p.price, image: p.image, variant: v, qty: 1 });
    saveCart();
    renderCart();
    showToast('Đã thêm sản phẩm vào giỏ hàng');
  }

  function renderCart() {
    const qty = state.cart.reduce((s, i) => s + i.qty, 0);
    const total = state.cart.reduce((s, i) => s + i.price * i.qty, 0);
    const badge = document.getElementById('cartBadge');
    const totalEl = document.getElementById('cartTotal');
    const box = document.getElementById('cartItems');
    if (badge) badge.textContent = qty;
    if (totalEl) totalEl.textContent = formatVND(total);
    if (!box) return;

    if (!state.cart.length) {
      box.innerHTML = `<p style="text-align:center;color:var(--text-muted);padding:32px 0;">Giỏ hàng đang trống.</p>`;
      return;
    }

    box.innerHTML = state.cart.map((item, idx) => `
      <div class="cart-item">
        <img src="${item.image}" alt="${item.name}" width="64" height="64" />
        <div style="flex:1;min-width:0;">
          <div style="font-size:13.5px;font-weight:600;">${item.name}</div>
          <div style="font-size:12px;color:var(--text-muted);margin:3px 0 8px;">${item.variant}</div>
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <strong>${formatVND(item.price * item.qty)}</strong>
            <div style="display:flex;align-items:center;gap:6px;">
              <button type="button" class="icon-close" style="width:26px;height:26px;" data-qty="${idx}" data-delta="-1">-</button>
              <span style="font-size:13px;min-width:16px;text-align:center;">${item.qty}</span>
              <button type="button" class="icon-close" style="width:26px;height:26px;" data-qty="${idx}" data-delta="1">+</button>
            </div>
          </div>
        </div>
      </div>
    `).join('');

    box.querySelectorAll('[data-qty]').forEach(btn => {
      btn.addEventListener('click', () => {
        const idx = Number(btn.dataset.qty);
        state.cart[idx].qty += Number(btn.dataset.delta);
        if (state.cart[idx].qty <= 0) state.cart.splice(idx, 1);
        saveCart();
        renderCart();
      });
    });
  }

  function checkoutViaZalo() {
    if (!state.cart.length) return showToast('Giỏ hàng đang trống!');
    const car = document.getElementById('custCar').value.trim() || 'Chưa ghi rõ dòng xe';
    const lines = state.cart.map((i, idx) => `${idx + 1}. ${i.name} (${i.variant}) x${i.qty} = ${formatVND(i.price * i.qty)}`).join('\n');
    const total = formatVND(state.cart.reduce((s, i) => s + i.price * i.qty, 0));
    navigator.clipboard?.writeText(`Chào ${cfg.brandName}, mình cần tư vấn đơn xe ${car}:\n${lines}\nTổng: ${total}`).catch(() => {});
    showToast('Đã sao chép đơn — Đang mở Zalo tư vấn...');
    setTimeout(() => window.open(`https://zalo.me/${cfg.zaloPhone}`, '_blank', 'noopener'), 500);
  }

  function resetFilters() {
    state.car = 'Tất cả xe';
    state.category = 'Tất cả';
    state.search = '';
    document.getElementById('searchInput').value = '';
    renderFilters();
    renderProducts();
  }

  function openOverlay(id) { document.getElementById(id).classList.add('is-open'); }
  function closeOverlay(id) { document.getElementById(id).classList.remove('is-open'); }

  // Event bindings
  document.getElementById('openCartBtn')?.addEventListener('click', () => openOverlay('cartOverlay'));
  document.getElementById('closeCartBtn')?.addEventListener('click', () => closeOverlay('cartOverlay'));
  document.getElementById('closeQvBtn')?.addEventListener('click', () => closeOverlay('quickViewOverlay'));
  document.getElementById('closeGuideBtn')?.addEventListener('click', () => closeOverlay('guideOverlay'));
  document.getElementById('checkoutZaloBtn')?.addEventListener('click', checkoutViaZalo);
  document.getElementById('resetFilterBtn')?.addEventListener('click', resetFilters);
  document.getElementById('sortSelect')?.addEventListener('change', (e) => { state.sort = e.target.value; renderProducts(); });
  document.getElementById('searchInput')?.addEventListener('input', (e) => { state.search = e.target.value; renderProducts(); });
  document.getElementById('heroFeatureBtn')?.addEventListener('click', () => openQuickView(1));

  // Photographic category tiles click -> filter & scroll
  document.querySelectorAll('[data-tile-cat]').forEach(tile => {
    tile.addEventListener('click', () => {
      state.car = 'Tất cả xe';
      state.category = tile.dataset.tileCat;
      renderFilters();
      renderProducts();
      document.getElementById('catalog').scrollIntoView({ behavior: 'smooth' });
    });
  });

  // Guide article triggers
  document.querySelectorAll('[data-guide-id]').forEach(btn => {
    btn.addEventListener('click', () => openGuide(btn.dataset.guideId));
  });

  ['quickViewOverlay', 'guideOverlay', 'cartOverlay'].forEach(id => {
    document.getElementById(id)?.addEventListener('click', (e) => {
      if (e.target.id === id) closeOverlay(id);
    });
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') ['quickViewOverlay', 'guideOverlay', 'cartOverlay'].forEach(closeOverlay);
  });

  function initAnalytics() {
    if (!cfg.ga4Id) return;
    const s = document.createElement('script');
    s.async = true;
    s.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(cfg.ga4Id)}`;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', cfg.ga4Id);
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[rel*="sponsored"]');
    if (a && typeof window.gtag === 'function') {
      window.gtag('event', 'affiliate_click', {
        link_url: a.href,
        link_text: a.textContent.trim(),
        page_path: window.location.pathname
      });
    }
  });

  initAnalytics();
  applyBranding();
  renderFilters();
  renderProducts();
  renderScentExplorer();
  renderCart();
})();

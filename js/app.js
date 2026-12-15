(function () {
  const cfg = window.STORE_CONFIG;
  const data = window.STORE_DATA;

  const state = {
    car: 'Tất cả xe',
    category: 'Tất cả',
    search: '',
    sort: 'featured',
    cart: JSON.parse(localStorage.getItem('vf_cart') || '[]')
  };

  const formatVND = (n) => n.toLocaleString('vi-VN') + 'đ';

  function saveCart() {
    localStorage.setItem('vf_cart', JSON.stringify(state.cart));
  }

  function showToast(msg) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.classList.add('is-show');
    clearTimeout(window._toastId);
    window._toastId = setTimeout(() => t.classList.remove('is-show'), 2500);
  }

  function applyBranding() {
    const isHybrid = cfg.salesMode === 'hybrid';
    document.title = `${cfg.brandName} — ${cfg.tagline}`;
    document.querySelectorAll('[data-brand-name]').forEach(el => el.textContent = cfg.brandName);
    document.querySelectorAll('[data-brand-short]').forEach(el => el.textContent = cfg.brandShort);
    document.querySelectorAll('[data-announcement]').forEach(el => el.textContent = cfg.announcement);
    document.querySelectorAll('[data-hotline]').forEach(el => el.textContent = cfg.hotlineDisplay);
    document.querySelectorAll('[data-zalo-link]').forEach(el => el.href = `https://zalo.me/${cfg.zaloPhone}`);
    document.querySelectorAll('[data-fb-link]').forEach(el => el.href = cfg.facebookUrl);
    document.querySelectorAll('[data-tiktok-profile]').forEach(el => el.href = cfg.tiktokProfileUrl);
    document.querySelectorAll('[data-shopee-store]').forEach(el => el.href = cfg.shopeeStoreUrl);

    const cartBtn = document.getElementById('openCartBtn');
    if (cartBtn) cartBtn.style.display = isHybrid ? 'inline-flex' : 'none';
  }

  function buildAffiliateButtons(item, extraClass = '') {
    const btns = [];
    if (item.shopeeUrl) {
      btns.push(`<a class="btn btn--shopee ${extraClass}" href="${item.shopeeUrl}" target="_blank" rel="noopener noreferrer sponsored">Shopee ↗</a>`);
    }
    if (item.tiktokUrl) {
      btns.push(`<a class="btn btn--tiktok ${extraClass}" href="${item.tiktokUrl}" target="_blank" rel="noopener noreferrer sponsored">TikTok Shop ↗</a>`);
    }
    return btns;
  }

  function renderFilters() {
    const heroPills = document.getElementById('heroCarPills');
    heroPills.innerHTML = data.carModels.slice(1, 8).map(car => `
      <button type="button" class="pill-btn ${state.car === car ? 'is-active' : ''}" data-hero-car="${car}">${car}</button>
    `).join('');

    const carBar = document.getElementById('carFilterBar');
    carBar.innerHTML = `<span class="filter-label">Dòng xe:</span>` + data.carModels.map(car => `
      <button type="button" class="pill-btn ${state.car === car ? 'is-active' : ''}" data-car="${car}">${car}</button>
    `).join('');

    const catBar = document.getElementById('categoryFilterBar');
    catBar.innerHTML = `<span class="filter-label">Danh mục:</span>` + data.categories.map(cat => `
      <button type="button" class="chip ${state.category === cat ? 'is-active' : ''}" data-cat="${cat}">${cat}</button>
    `).join('');

    heroPills.querySelectorAll('[data-hero-car]').forEach(btn => {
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
      const okCat = state.category === 'Tất cả' || p.category === state.category;
      const okSearch = !q || p.name.toLowerCase().includes(q) || p.category.toLowerCase().includes(q) || p.cars.some(c => c.toLowerCase().includes(q));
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
    document.getElementById('resultCount').textContent = `Hiển thị ${list.length} sản phẩm${state.car !== 'Tất cả xe' ? ' tương thích ' + state.car : ''}`;

    if (!list.length) {
      grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:40px;background:var(--surface);border:1px solid var(--border);border-radius:14px;">Không tìm thấy sản phẩm phù hợp. <button type="button" id="emptyResetBtn" style="border:none;background:none;color:var(--primary);text-decoration:underline;cursor:pointer;font-weight:600;">Xem tất cả</button></div>`;
      document.getElementById('emptyResetBtn').addEventListener('click', resetFilters);
      return;
    }

    grid.innerHTML = list.map(p => {
      const discount = Math.round((1 - p.price / p.oldPrice) * 100);
      const affiliateBtns = buildAffiliateButtons(p);
      return `
        <article class="product-card">
          <div class="product-card__media" data-qv="${p.id}">
            <img src="${p.image}" alt="${p.name}" loading="lazy" />
            <span class="badge badge--left">${p.badge}</span>
            <span class="badge badge--right">-${discount}%</span>
          </div>
          <div class="product-card__body">
            <div>
              <div class="product-card__meta">
                <span>${p.category}</span>
                <span>★ ${p.rating} · Đã bán ${p.sold}</span>
              </div>
              <h3 class="product-card__title" data-qv="${p.id}">${p.name}</h3>
              <div class="car-tags">
                ${p.cars.slice(0, 4).map(c => `<span class="car-tag">${c}</span>`).join('')}
                ${p.cars.length > 4 ? `<span class="car-tag">+${p.cars.length - 4}</span>` : ''}
              </div>
            </div>
            <div>
              <div class="price-row">
                <span class="price-now">${formatVND(p.price)}</span>
                <span class="price-old">${formatVND(p.oldPrice)}</span>
              </div>
              ${isHybrid ? `<button type="button" class="btn btn--primary" style="width:100%;margin-top:10px;" data-add="${p.id}">Thêm vào giỏ hàng</button>` : ''}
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

  function renderCombos() {
    const grid = document.getElementById('comboGrid');
    grid.innerHTML = data.combos.map(c => {
      const affiliateBtns = buildAffiliateButtons(c);
      return `
        <article class="combo-card">
          <div>
            <span class="combo-save">${c.save}</span>
            <h3>${c.title}</h3>
            <p>${c.subtitle}</p>
            <ul class="combo-list">
              ${c.items.map(item => `<li>✓ ${item}</li>`).join('')}
            </ul>
          </div>
          <div>
            <div class="combo-foot" style="margin-bottom:10px;">
              <div>
                <small style="color:var(--text-muted);display:block;font-size:12px;">Tham khảo trọn bộ</small>
                <strong style="font-size:17px;">${formatVND(c.price)}</strong>
              </div>
            </div>
            <div class="card-actions ${affiliateBtns.length === 1 ? 'card-actions--single' : ''}" style="margin-top:0;">
              ${affiliateBtns.join('')}
            </div>
          </div>
        </article>
      `;
    }).join('');
  }

  function openQuickView(id) {
    const p = data.products.find(x => x.id === id);
    if (!p) return;
    const isHybrid = cfg.salesMode === 'hybrid';
    const affiliateBtns = buildAffiliateButtons(p);
    document.getElementById('quickViewBody').innerHTML = `
      <div class="qv-grid">
        <img src="${p.image}" alt="${p.name}" style="border-radius:14px;border:1px solid var(--border);aspect-ratio:1/1;object-fit:cover;" />
        <div style="display:flex;flex-direction:column;gap:12px;">
          <span style="font-size:12px;font-weight:700;color:var(--primary);">${p.category} · ★ ${p.rating}</span>
          <h3 style="margin:0;font-size:18px;line-height:1.35;">${p.name}</h3>
          <div style="display:flex;align-items:baseline;gap:10px;">
            <strong style="font-size:22px;">${formatVND(p.price)}</strong>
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
            <div class="card-actions ${affiliateBtns.length === 1 ? 'card-actions--single' : ''}" style="margin-top:0;">
              ${affiliateBtns.join('')}
            </div>
          </div>
        </div>
      </div>
    `;
    const addBtn = document.getElementById('qvAddBtn');
    if (addBtn) {
      addBtn.addEventListener('click', () => {
        const variant = document.getElementById('qvVariant').value;
        addToCart(p.id, variant);
        closeOverlay('quickViewOverlay');
      });
    }
    openOverlay('quickViewOverlay');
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
    showToast('Đã thêm vào giỏ hàng');
  }

  function renderCart() {
    const qty = state.cart.reduce((s, i) => s + i.qty, 0);
    const total = state.cart.reduce((s, i) => s + i.price * i.qty, 0);
    document.getElementById('cartBadge').textContent = qty;
    document.getElementById('cartTotal').textContent = formatVND(total);

    const box = document.getElementById('cartItems');
    if (!state.cart.length) {
      box.innerHTML = `<p style="text-align:center;color:var(--text-muted);padding:32px 0;">Giỏ hàng đang trống.</p>`;
      return;
    }

    box.innerHTML = state.cart.map((item, idx) => `
      <div class="cart-item">
        <img src="${item.image}" alt="${item.name}" />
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
        const delta = Number(btn.dataset.delta);
        state.cart[idx].qty += delta;
        if (state.cart[idx].qty <= 0) state.cart.splice(idx, 1);
        saveCart();
        renderCart();
      });
    });
  }

  function checkoutViaZalo() {
    if (!state.cart.length) {
      showToast('Giỏ hàng đang trống!');
      return;
    }
    const car = document.getElementById('custCar').value.trim() || 'Chưa ghi rõ dòng xe';
    const lines = state.cart.map((i, idx) => `${idx + 1}. ${i.name} (${i.variant}) x${i.qty} = ${formatVND(i.price * i.qty)}`).join('\n');
    const total = formatVND(state.cart.reduce((s, i) => s + i.price * i.qty, 0));
    const message = `Chào ${cfg.brandName}, mình muốn đặt hàng cho xe ${car}:\n${lines}\nTổng tạm tính: ${total}`;
    navigator.clipboard?.writeText(message).catch(() => {});
    showToast('Đã sao chép đơn hàng — Đang mở Zalo tư vấn...');
    setTimeout(() => {
      window.open(`https://zalo.me/${cfg.zaloPhone}`, '_blank', 'noopener');
    }, 600);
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

  // Bindings
  document.getElementById('openCartBtn').addEventListener('click', () => openOverlay('cartOverlay'));
  document.getElementById('closeCartBtn').addEventListener('click', () => closeOverlay('cartOverlay'));
  document.getElementById('closeQvBtn').addEventListener('click', () => closeOverlay('quickViewOverlay'));
  document.getElementById('checkoutZaloBtn').addEventListener('click', checkoutViaZalo);
  document.getElementById('sortSelect').addEventListener('change', (e) => { state.sort = e.target.value; renderProducts(); });
  document.getElementById('searchInput').addEventListener('input', (e) => { state.search = e.target.value; renderProducts(); });
  document.getElementById('heroFeatureBtn').addEventListener('click', () => openQuickView(1));

  document.querySelectorAll('[data-scent-filter]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.car = 'Tất cả xe';
      state.category = 'Nước hoa';
      renderFilters();
      renderProducts();
      document.getElementById('catalog').scrollIntoView({ behavior: 'smooth' });
    });
  });

  ['quickViewOverlay', 'cartOverlay'].forEach(id => {
    document.getElementById(id).addEventListener('click', (e) => {
      if (e.target.id === id) closeOverlay(id);
    });
  });

  applyBranding();
  renderFilters();
  renderProducts();
  renderCombos();
  renderCart();
})();

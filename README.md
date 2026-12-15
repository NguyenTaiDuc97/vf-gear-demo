# VF Gear Studio — Web Phụ Kiện VinFast & Nước Hoa Ô Tô (Shopee + TikTok Affiliate)

Website tĩnh siêu nhẹ dành cho bán phụ kiện xe điện VinFast (`VF 3`, `VF 5`, `VF 6`, `VF 7`, `VF 8`, `VF 9`, `VF e34`) và nước hoa ô tô, tối ưu sẵn cho **Shopee Affiliate** và **TikTok Shop Affiliate**.

## Cách gắn link Shopee & TikTok Shop để lấy hoa hồng (làm trực tiếp trên web GitHub)

1. Mở file **`data/products.js`** trên GitHub → bấm biểu tượng cây bút (**Edit this file**).
2. Với mỗi sản phẩm, dán link rút gọn Affiliate của bạn vào 2 dòng:
   ```js
   shopeeUrl: 'https://s.shopee.vn/xxxxxx',
   tiktokUrl: 'https://vt.tiktok.com/xxxxxx',
   ```
   *(Món nào chỉ có trên 1 sàn thì để `''` ở sàn còn lại — nút tương ứng sẽ tự động ẩn.)*
3. Bấm **Commit changes** → chờ khoảng 30–60 giây là trang web tự cập nhật!

## Cách đổi tên shop, số Zalo hoặc bật giỏ hàng tự bán

1. Mở file **`data/config.js`** → bấm **Edit**.
2. Đổi `brandName`, `zaloPhone`, `facebookUrl`, `tiktokProfileUrl`, `shopeeStoreUrl`.
3. `salesMode`:
   - `'affiliate'`: Thuần kéo đơn Shopee + TikTok Shop lấy hoa hồng.
   - `'hybrid'`: Bật thêm giỏ hàng + gửi đơn qua Zalo nếu bạn tự nhập hàng bán trực tiếp.

## Cách gắn tên miền riêng sau khi mua

1. Vào tab **Settings** → **Pages** → mục **Custom domain** → nhập tên miền của bạn (ví dụ `vfgear.vn`) và bấm **Save**.
2. Trỏ DNS bản ghi `A` (hoặc `CNAME` về `<username>.github.io`) tại nhà cung cấp tên miền → bật **Enforce HTTPS**.

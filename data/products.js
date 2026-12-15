// =========================================================================
// DANH SÁCH SẢN PHẨM, COMBO, NỐT HƯƠNG & BÀI VIẾT SEO
// Cách gắn link lấy hoa hồng:
// 1. Dán link rút gọn Shopee Tiếp thị liên kết vào `shopeeUrl`
// 2. Dán link sản phẩm TikTok Shop Affiliate vào `tiktokUrl`
// (Để trống '' nếu sản phẩm chỉ bán trên 1 sàn — nút sẽ tự động ẩn)
// =========================================================================

window.STORE_DATA = {
  carModels: [
    'Tất cả xe',
    'VF 3',
    'VF 5',
    'VF 6',
    'VF 7',
    'VF 8',
    'VF 9',
    'VF e34',
    'Dùng chung'
  ],

  categories: [
    'Tất cả',
    'Nước hoa',
    'Nội thất & Thảm',
    'Sạc xe điện',
    'Công nghệ',
    'Chăm sóc xe'
  ],

  products: [
    {
      id: 1,
      sku: 'VFG-PERF-01',
      name: 'Nước hoa ô tô khuếch tán tinh dầu hợp kim CNC — Hương Gỗ & Trà Trắng',
      category: 'Nước hoa',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 389000,
      oldPrice: 490000,
      sold: '1,2k',
      rating: 4.9,
      reviews: 318,
      badge: 'Bán chạy #1',
      highlight: 'Tinh dầu tự nhiên không cồn · Chịu nhiệt 70°C',
      image: 'assets/images/car-perfume.webp',
      variants: ['Hương Gỗ Tuyết Tùng', 'Trà Trắng Thanh Mát', 'Biển Xanh Khử Mùi'],
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20o%20to%20cao%20cap',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Thiết kế nhôm CNC nguyên khối an toàn dưới nắng nóng, tinh dầu chiết xuất thực vật không cồn, khuếch tán dịu nhẹ 45–60 ngày — đặc biệt phù hợp khoang xe điện kín.'
    },
    {
      id: 2,
      sku: 'VFG-MAT-02',
      name: 'Thảm sàn đúc khuôn TPE 3D tràn viền chuẩn form VinFast (Không mùi)',
      category: 'Nội thất & Thảm',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34'],
      price: 1290000,
      oldPrice: 1650000,
      sold: '860',
      rating: 4.9,
      reviews: 245,
      badge: 'Chuẩn form 3D',
      highlight: 'Scan Laser 3D theo sàn zin · Chống nước 100%',
      image: 'assets/images/tpe-mats.webp',
      variants: ['Form VF 3', 'Form VF 5 / Herio', 'Form VF 6', 'Form VF 7', 'Form VF 8 / 9'],
      shopeeUrl: 'https://shopee.vn/search?keyword=tham%20san%20tpe%20vinfast',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Nhựa nguyên sinh TPE không mùi nhựa độc hại khi đậu ngoài trời nắng, thành vách cao giữ nước mưa và cát bụi, xịt rửa khô nhanh trong 2 phút.'
    },
    {
      id: 3,
      sku: 'VFG-CHG-03',
      name: 'Bộ sạc di động xe điện VinFast 7kW Type-2 (Điều chỉnh dòng 8A–32A)',
      category: 'Sạc xe điện',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34'],
      price: 3450000,
      oldPrice: 4200000,
      sold: '430',
      rating: 4.8,
      reviews: 124,
      badge: 'Bảo hành 24T',
      highlight: 'Chống nước IP65 · Tự ngắt khi đầy / quá nhiệt',
      image: 'assets/images/ev-charger.webp',
      variants: ['Bản 3.5kW (Cắm ổ gia đình)', 'Bản 7kW (Sạc nhanh tại nhà)'],
      shopeeUrl: 'https://shopee.vn/search?keyword=sac%20di%20dong%20vinfast%207kw',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Màn hình OLED theo dõi điện áp, dòng sạc và nhiệt độ trực tiếp. Hỗ trợ hẹn giờ sạc đêm tiết kiệm điện, đi kèm túi đựng cáp chống sốc để cốp xe.'
    },
    {
      id: 4,
      sku: 'VFG-KIT-04',
      name: 'Combo nội thất gọn gàng: Khay bệ tỳ tay + Giá đỡ nam châm + Ốp chìa khóa',
      category: 'Nội thất & Thảm',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7'],
      price: 520000,
      oldPrice: 680000,
      sold: '1,5k',
      rating: 4.9,
      reviews: 412,
      badge: 'Hot VF 3 / VF 5',
      highlight: 'Lắp đặt 30 giây · Không khoan cắt taplo',
      image: 'assets/images/interior-kit.webp',
      variants: ['Bộ cho VF 3', 'Bộ cho VF 5', 'Bộ cho VF 6 / VF 7'],
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf3',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Giải quyết triệt để điểm thiếu hộc đồ trên VF 3 & VF 5: khay chia ngăn có lót cao su chống trượt, ốp chìa khóa silicon chống sốc và giá kẹp điện thoại MagSafe.'
    },
    {
      id: 5,
      sku: 'VFG-CAM-05',
      name: 'Camera hành trình 4K siêu gọn ẩn sau gương chiếu hậu (Sony Starvis)',
      category: 'Công nghệ',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 1690000,
      oldPrice: 2190000,
      sold: '610',
      rating: 4.8,
      reviews: 186,
      badge: 'Ghi hình đêm 4K',
      highlight: 'Cắm cổng zin không cắt dây · Xem WiFi trên App',
      image: 'assets/images/dashcam-4k.webp',
      variants: ['Cam trước 4K', 'Cam trước 4K + Sau FullHD'],
      shopeeUrl: 'https://shopee.vn/search?keyword=camera%20hanh%20trinh%204k%20o%20to',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Cảm biến Sony Starvis 2 ghi rõ biển số ban đêm và trời mưa, thân máy nhỏ gọn giấu sau gương không che tầm nhìn, giữ nguyên bảo hành điện xe VinFast.'
    },
    {
      id: 6,
      sku: 'VFG-CARE-06',
      name: 'Hộp quà chăm sóc nội thất & Nước hoa kẹp cửa gió nhôm phay cao cấp',
      category: 'Chăm sóc xe',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 459000,
      oldPrice: 590000,
      sold: '740',
      rating: 4.9,
      reviews: 204,
      badge: 'Quà tặng xe mới',
      highlight: 'Hộp quà sang trọng · Dưỡng ghế da chống UV',
      image: 'assets/images/car-care.webp',
      variants: ['Set Khử mùi + Dưỡng da', 'Set Nước hoa kẹp gió + Khăn lau'],
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20kep%20cua%20gio%20o%20to',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Bộ 3 món vệ sinh & làm thơm khoang lái: xịt dưỡng taplo/ghế da không bóng nhờn, khăn microfiber 500GSM lau màn hình không trầy và kẹp nước hoa hợp kim.'
    }
  ],

  scents: [
    {
      id: 'cedar',
      name: 'Gỗ Tuyết Tùng & Da Thuộc',
      tag: 'Sang trọng · Lịch lãm',
      bestFor: 'VinFast VF 7, VF 8, VF 9',
      intensity: 'Vừa phải (3/5)',
      top: 'Cam Bergamot, Hạt tiêu hồng',
      heart: 'Gỗ tuyết tùng Atlas, Xô thơm',
      base: 'Da thuộc trầm ấm, Hổ phách',
      desc: 'Tạo cảm giác khoang lái hạng sang chuẩn xe Đức, khử mùi ẩm mùa mưa cực tốt mà không bị nồng gắt.',
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20o%20to%20mui%20go%20tuyet%20tung',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'whitetea',
      name: 'Trà Trắng & Cam Chanh',
      tag: 'Thanh mát · Chống say xe',
      bestFor: 'Xe gia đình VF 5, VF 6, VF e34',
      intensity: 'Nhẹ nhàng (2/5)',
      top: 'Chanh vàng Ý, Lá bạc hà',
      heart: 'Trà trắng thượng hạng, Hoa nhài',
      base: 'Xạ hương trắng, Gỗ đàn hương nhẹ',
      desc: 'Lựa chọn số 1 cho gia đình có trẻ nhỏ hoặc người dễ say xe — dịu nhẹ, thoáng mũi ngay khi bật điều hòa.',
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20o%20to%20mui%20tra%20trang',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'ocean',
      name: 'Biển Xanh & Thảo Mộc',
      tag: 'Khử mùi nhựa xe mới',
      bestFor: 'Xe mới nhận VF 3, VF 5, Herio Green',
      intensity: 'Tươi mát (3/5)',
      top: 'Gió biển, Quýt xanh',
      heart: 'Hương thảo, Bạch đàn',
      base: 'Gỗ lũa, Rêu sồi',
      desc: 'Trung hòa nhanh mùi nhựa và mùi da mới trên xe vừa rời đại lý, mang lại không khí trong lành suốt chặng đường phố.',
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20khu%20mui%20o%20to%20bien%20xanh',
      tiktokUrl: 'https://www.tiktok.com/shop'
    }
  ],

  combos: [
    {
      id: 'vf3',
      title: 'Gói City Pack — VF 3',
      subtitle: '4 món thiết yếu nhất ngay ngày nhận xe',
      items: ['Thảm sàn TPE 3D chuẩn form VF 3', 'Khay đồ trung tâm + Ốp chìa khóa', 'Nước hoa khử mùi nhựa xe mới', 'Kính cường lực màn hình 10 inch'],
      price: 1890000,
      save: 'Tiết kiệm 360k',
      featured: false,
      shopeeUrl: 'https://shopee.vn/search?keyword=combo%20phu%20kien%20vf3',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'vf56',
      title: 'Gói Family Pack — VF 5 / VF 6',
      subtitle: 'Bán chạy nhất cho xe gia đình & đi phố',
      items: ['Full bộ thảm sàn + lót cốp TPE 3D', 'Camera hành trình 4K ghi hình đêm', 'Nước hoa CNC hương Trà Trắng chống say xe', 'Giá đỡ điện thoại nam châm taplo'],
      price: 3150000,
      save: 'Tiết kiệm 520k',
      featured: true,
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf5%20vf6',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'vf789',
      title: 'Gói Executive Pack — VF 7 / VF 8 / VF 9',
      subtitle: 'Nâng tầm khoang lái & chủ động sạc tại nhà',
      items: ['Bộ sạc di động 7kW Type-2 có màn OLED', 'Nước hoa CNC hương Gỗ Tuyết Tùng', 'Hộp quà dưỡng da nội thất chống UV', 'Rèm che nắng kính trần cách nhiệt'],
      price: 4090000,
      save: 'Tiết kiệm 650k',
      featured: false,
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf8%20vf9',
      tiktokUrl: 'https://www.tiktok.com/shop'
    }
  ],

  guides: [
    {
      id: 'vf3-essentials',
      tag: 'Kinh nghiệm VF 3',
      readTime: '4 phút đọc',
      title: 'Top 5 phụ kiện VinFast VF 3 nên lắp ngay khi mới nhận xe (Không tốn tiền oan)',
      excerpt: 'Danh sách ưu tiên thực tế từ hàng trăm chủ xe VF 3: từ thảm TPE, khay tỳ tay đến nước hoa khử mùi nhựa mới.',
      content: `
        <p>VinFast VF 3 là mẫu mini SUV cực kỳ thực dụng để đi phố, nhưng để khoang xe sạch, tiện và bền lâu thì có 5 món chủ xe nên trang bị ngay tuần đầu:</p>
        <ol>
          <li><strong>Thảm sàn đúc TPE 3D:</strong> Sàn nỉ zin rất dễ bám bùn đất và ẩm mùi vào mùa mưa. Thảm TPE đúc theo form sàn VF 3 không mùi nhựa và chỉ mất 2 phút xịt rửa.</li>
          <li><strong>Khay chứa đồ trung tâm &amp; Bệ tỳ tay:</strong> Tăng chỗ để điện thoại, thẻ gửi xe, chai nước gọn gàng mà không cần khoan đục.</li>
          <li><strong>Nước hoa tinh dầu thiên nhiên:</strong> Xe mới thường có mùi nhựa và keo nội thất; nên chọn nhóm hương <em>Trà Trắng</em> hoặc <em>Biển Xanh</em> dịu nhẹ, tránh sáp hóa học gây đau đầu.</li>
          <li><strong>Camera hành trình cắm tẩu/USB zin:</strong> Bảo vệ quyền lợi khi lưu thông trong phố đông, giữ nguyên hệ thống điện zin của xe.</li>
          <li><strong>Ốp chìa khóa + Dán cường lực màn hình:</strong> Chi phí rất rẻ nhưng chống xước dăm màn hình giải trí cực hiệu quả.</li>
        </ol>
      `,
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf3',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'car-perfume-guide',
      tag: 'Nước hoa ô tô',
      readTime: '3 phút đọc',
      title: 'Cách chọn nước hoa ô tô cho xe điện không bị nồng, chống say xe hiệu quả',
      excerpt: 'Vì sao khoang xe điện cần chọn nước hoa khác xe xăng? So sánh tinh dầu khuếch tán, kẹp cửa gió và sáp thơm.',
      content: `
        <p>Khác với xe xăng, khoang xe điện VinFast vận hành cực kỳ yên tĩnh và độ kín gió cao. Nếu dùng nước hoa nồng cồn hoặc hương liệu tổng hợp giá rẻ, mùi sẽ bị bí và dễ gây nhức đầu cho người ngồi sau.</p>
        <ul>
          <li><strong>Ưu tiên tinh dầu không cồn:</strong> Bền mùi 45–60 ngày, an toàn khi đỗ xe dưới nắng nóng 40°C tại Việt Nam.</li>
          <li><strong>Chọn vỏ hợp kim CNC hoặc thủy tinh dày:</strong> Hạn chế biến dạng hoặc chảy nhựa trên taplo.</li>
          <li><strong>Chọn mùi theo đối tượng đi xe:</strong> Đi gia đình có trẻ nhỏ chọn <em>Trà Trắng / Cam Chanh</em>; đi gặp đối tác chọn <em>Gỗ Tuyết Tùng / Da Thuộc</em>.</li>
        </ul>
      `,
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20o%20to%20cao%20cap',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      id: 'ev-charger-guide',
      tag: 'Sạc xe điện',
      readTime: '5 phút đọc',
      title: 'Nên mua sạc di động 3.5kW hay 7kW cho VinFast VF 5, VF 6, VF 8 tại nhà?',
      excerpt: 'Phân tích chi tiết thời gian sạc qua đêm, yêu cầu dây dẫn tiếp địa và cách chọn bộ sạc an toàn IP65.',
      content: `
        <p>Sạc tại nhà qua đêm giúp chủ xe điện tiết kiệm thời gian tối đa và luôn sẵn sàng 80–100% pin mỗi sáng:</p>
        <ul>
          <li><strong>Bộ sạc di động 3.5kW:</strong> Cắm trực tiếp ổ cắm dân dụng 220V (nên dùng dây tối thiểu 2.5mm² có tiếp địa). Phù hợp cho VF 3 và nhu cầu đi phố dưới 100 km/ngày.</li>
          <li><strong>Bộ sạc 7kW Type-2 điều chỉnh dòng 8A–32A:</strong> Rút ngắn một nửa thời gian sạc cho VF 5, VF 6, VF 7, VF 8, VF 9; nên lắp CB riêng 40A và dây dẫn 6.0mm² để an toàn tuyệt đối.</li>
          <li><strong>Tiêu chuẩn bắt buộc:</strong> Chọn loại có cảm biến nhiệt độ đầu phích cắm, tự ngắt khi quá dòng và chuẩn chống nước tối thiểu IP65.</li>
        </ul>
      `,
      shopeeUrl: 'https://shopee.vn/search?keyword=sac%20di%20dong%20vinfast%207kw',
      tiktokUrl: 'https://www.tiktok.com/shop'
    }
  ]
};

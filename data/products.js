// =========================================================================
// DANH SÁCH SẢN PHẨM & LINK AFFILIATE (SHOPEE + TIKTOK SHOP)
// Cách gắn link lấy hoa hồng:
// 1. Copy link rút gọn từ Shopee Tiếp thị liên kết -> dán vào `shopeeUrl`
// 2. Copy link sản phẩm từ TikTok Shop Affiliate -> dán vào `tiktokUrl`
// (Nếu món nào chỉ bán trên 1 sàn, để trống '' ở sàn còn lại — nút sẽ tự ẩn!)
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
      name: 'Nước hoa ô tô khuếch tán tinh dầu hợp kim CNC — Hương Gỗ & Trà Trắng',
      category: 'Nước hoa',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 389000,
      oldPrice: 490000,
      sold: '1,2k',
      rating: 4.9,
      badge: 'Bán chạy',
      image: 'assets/images/car-perfume.jpg',
      variants: ['Hương Gỗ Tuyết Tùng', 'Trà Trắng Thanh Mát', 'Biển Xanh Khử Mùi'],
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20o%20to%20cao%20cap',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Thiết kế nhôm nguyên khối chịu nhiệt tốt dưới nắng, tinh dầu thiên nhiên không cồn, lưu hương dịu nhẹ 45–60 ngày cho khoang xe điện.'
    },
    {
      id: 2,
      name: 'Thảm sàn đúc khuôn TPE 3D tràn viền chuẩn form VinFast (Không mùi)',
      category: 'Nội thất & Thảm',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34'],
      price: 1290000,
      oldPrice: 1650000,
      sold: '860',
      rating: 4.9,
      badge: 'Chuẩn form 3D',
      image: 'assets/images/tpe-mats.jpg',
      variants: ['Form VF 3', 'Form VF 5 / Herio', 'Form VF 6', 'Form VF 7', 'Form VF 8 / 9'],
      shopeeUrl: 'https://shopee.vn/search?keyword=tham%20san%20tpe%20vinfast',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Nhựa nguyên sinh TPE chống nước tuyệt đối, gờ cao giữ cát bụi và nước mưa, xịt rửa sạch trong 2 phút, lắp đặt khớp chốt zin.'
    },
    {
      id: 3,
      name: 'Bộ sạc di động xe điện VinFast 7kW Type-2 (Điều chỉnh dòng 8A–32A)',
      category: 'Sạc xe điện',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34'],
      price: 3450000,
      oldPrice: 4200000,
      sold: '430',
      rating: 4.8,
      badge: 'Bảo hành 24T',
      image: 'assets/images/ev-charger.jpg',
      variants: ['Bản 3.5kW (Cắm ổ gia đình)', 'Bản 7kW (Sạc nhanh tại nhà)'],
      shopeeUrl: 'https://shopee.vn/search?keyword=sac%20di%20dong%20vinfast%207kw',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Màn hình hiển thị công suất & nhiệt độ, chống nước IP65, tự ngắt khi đầy hoặc quá tải. Kèm túi đựng cáp gọn gàng để cốp.'
    },
    {
      id: 4,
      name: 'Combo nội thất gọn gàng: Khay bệ tỳ tay + Giá đỡ nam châm + Ốp chìa khóa',
      category: 'Nội thất & Thảm',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7'],
      price: 520000,
      oldPrice: 680000,
      sold: '1,5k',
      rating: 4.9,
      badge: 'Hot VF 3/5',
      image: 'assets/images/interior-kit.jpg',
      variants: ['Bộ cho VF 3', 'Bộ cho VF 5', 'Bộ cho VF 6 / VF 7'],
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf3',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Tối ưu hộc đồ trung tâm, ốp chìa khóa silicon ôm khít chống va đập và giá đỡ điện thoại nam châm chắc chắn.'
    },
    {
      id: 5,
      name: 'Camera hành trình 4K siêu gọn ẩn sau gương chiếu hậu (WiFi App)',
      category: 'Công nghệ',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 1690000,
      oldPrice: 2190000,
      sold: '610',
      rating: 4.8,
      badge: 'Ghi hình đêm',
      image: 'assets/images/dashcam-4k.jpg',
      variants: ['Cam trước 4K', 'Cam trước 4K + Sau FullHD'],
      shopeeUrl: 'https://shopee.vn/search?keyword=camera%20hanh%20trinh%204k%20o%20to',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Cảm biến Sony Starvis nhìn rõ biển số ban đêm, cắm nguồn zin không cắt dây điện xe VinFast, tải video nhanh qua WiFi.'
    },
    {
      id: 6,
      name: 'Hộp quà chăm sóc nội thất & Nước hoa kẹp cửa gió nhôm phay cao cấp',
      category: 'Chăm sóc xe',
      cars: ['VF 3', 'VF 5', 'VF 6', 'VF 7', 'VF 8', 'VF 9', 'VF e34', 'Dùng chung'],
      price: 459000,
      oldPrice: 590000,
      sold: '740',
      rating: 4.9,
      badge: 'Quà tặng xe mới',
      image: 'assets/images/car-care.jpg',
      variants: ['Set Khử mùi + Dưỡng da', 'Set Nước hoa kẹp gió + Khăn lau'],
      shopeeUrl: 'https://shopee.vn/search?keyword=nuoc%20hoa%20kep%20cua%20gio%20o%20to',
      tiktokUrl: 'https://www.tiktok.com/shop',
      desc: 'Dung dịch vệ sinh dưỡng ghế da/taplo chống tia UV, khăn microfiber không trầy màn hình và bộ nước hoa kẹp cửa gió.'
    }
  ],

  combos: [
    {
      title: 'Combo Mới Nhận Xe VF 3',
      subtitle: '4 món cần lắp ngay ngày đầu lấy xe',
      items: ['Thảm TPE 3D VF 3', 'Khay đồ + Ốp chìa khóa', 'Nước hoa khử mùi xe mới', 'Kính cường lực màn hình'],
      price: 1890000,
      save: 'Tiết kiệm 360k',
      shopeeUrl: 'https://shopee.vn/search?keyword=combo%20phu%20kien%20vf3',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      title: 'Combo Gia Đình VF 5 / VF 6',
      subtitle: 'Tiện nghi đi phố & đi chơi cuối tuần',
      items: ['Thảm sàn + lót cốp TPE', 'Camera hành trình 4K', 'Nước hoa trà trắng chống say xe'],
      price: 3150000,
      save: 'Tiết kiệm 520k',
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf5%20vf6',
      tiktokUrl: 'https://www.tiktok.com/shop'
    },
    {
      title: 'Combo Sang Trọng VF 7 / VF 8 / VF 9',
      subtitle: 'Nâng tầm khoang lái & chủ động sạc nhà',
      items: ['Bộ sạc di động 7kW Type-2', 'Nước hoa CNC hương Gỗ Tuyết Tùng', 'Hộp chăm sóc nội thất cao cấp'],
      price: 4090000,
      save: 'Tiết kiệm 650k',
      shopeeUrl: 'https://shopee.vn/search?keyword=phu%20kien%20vinfast%20vf8%20vf9',
      tiktokUrl: 'https://www.tiktok.com/shop'
    }
  ]
};

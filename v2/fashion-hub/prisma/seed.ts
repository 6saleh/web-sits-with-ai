// prisma/seed.ts
// ملف إضافة بيانات تجريبية لمتجر Fashion Hub

import { PrismaClient, UserRole } from '@prisma/client'
import bcrypt from 'bcryptjs'

const prisma = new PrismaClient()

async function main() {
  console.log('🌱 بدء إضافة البيانات التجريبية...')

  // =======================
  // إنشاء المستخدمين
  // =======================
  
  // مستخدم مدير
  const adminUser = await prisma.user.upsert({
    where: { email: 'admin@fashionhub.com' },
    update: {},
    create: {
      email: 'admin@fashionhub.com',
      name: 'مدير المتجر',
      password: await bcrypt.hash('admin123', 12), // تشفير كلمة المرور
      role: UserRole.ADMIN,
    },
  })

  // عملاء تجريبيون
  const customer1 = await prisma.user.upsert({
    where: { email: 'ahmed@example.com' },
    update: {},
    create: {
      email: 'ahmed@example.com',
      name: 'أحمد محمد',
      password: await bcrypt.hash('customer123', 12),
      role: UserRole.CUSTOMER,
    },
  })

  const customer2 = await prisma.user.upsert({
    where: { email: 'sara@example.com' },
    update: {},
    create: {
      email: 'sara@example.com',
      name: 'سارة علي',
      password: await bcrypt.hash('customer123', 12),
      role: UserRole.CUSTOMER,
    },
  })

  console.log('✅ تم إنشاء المستخدمين')

  // =======================
  // إنشاء الفئات
  // =======================
  
  const menCategory = await prisma.category.upsert({
    where: { slug: 'men' },
    update: {},
    create: {
      name: 'ملابس رجالية',
      slug: 'men',
      description: 'مجموعة متنوعة من الملابس الرجالية العصرية',
      image: '/images/categories/men.jpg',
      order: 1,
    },
  })

  const womenCategory = await prisma.category.upsert({
    where: { slug: 'women' },
    update: {},
    create: {
      name: 'ملابس نسائية',
      slug: 'women',
      description: 'أحدث صيحات الموضة النسائية',
      image: '/images/categories/women.jpg',
      order: 2,
    },
  })

  const kidsCategory = await prisma.category.upsert({
    where: { slug: 'kids' },
    update: {},
    create: {
      name: 'ملابس أطفال',
      slug: 'kids',
      description: 'ملابس مريحة وآمنة للأطفال',
      image: '/images/categories/kids.jpg',
      order: 3,
    },
  })

  console.log('✅ تم إنشاء الفئات')

  // =======================
  // إنشاء المنتجات الرجالية
  // =======================
  
  const product1 = await prisma.product.upsert({
    where: { slug: 'classic-white-shirt' },
    update: {},
    create: {
      name: 'قميص أبيض كلاسيكي',
      slug: 'classic-white-shirt',
      description: 'قميص أبيض أنيق مناسب للمناسبات الرسمية والعملية',
      price: 150.00,
      comparePrice: 200.00,
      sku: 'MEN-SHIRT-001',
      stock: 50,
      images: [
        '/images/products/men-shirt-1.jpg',
        '/images/products/men-shirt-2.jpg'
      ],
      categoryId: menCategory.id,
      isFeatured: true,
      metaTitle: 'قميص أبيض كلاسيكي للرجال',
      metaDescription: 'قميص أبيض عالي الجودة مناسب لجميع المناسبات',
    },
  })

  const product2 = await prisma.product.upsert({
    where: { slug: 'casual-jeans' },
    update: {},
    create: {
      name: 'بنطال جينز كاجوال',
      slug: 'casual-jeans',
      description: 'بنطال جينز مريح بقصة عصرية',
      price: 250.00,
      sku: 'MEN-JEANS-001',
      stock: 30,
      images: [
        '/images/products/men-jeans-1.jpg',
        '/images/products/men-jeans-2.jpg'
      ],
      categoryId: menCategory.id,
      isFeatured: true,
    },
  })

  // =======================
  // إنشاء المنتجات النسائية
  // =======================
  
  const product3 = await prisma.product.upsert({
    where: { slug: 'elegant-dress' },
    update: {},
    create: {
      name: 'فستان أنيق',
      slug: 'elegant-dress',
      description: 'فستان أنيق مناسب للمناسبات الخاصة',
      price: 350.00,
      comparePrice: 450.00,
      sku: 'WOMEN-DRESS-001',
      stock: 25,
      images: [
        '/images/products/women-dress-1.jpg',
        '/images/products/women-dress-2.jpg'
      ],
      categoryId: womenCategory.id,
      isFeatured: true,
    },
  })

  const product4 = await prisma.product.upsert({
    where: { slug: 'casual-blouse' },
    update: {},
    create: {
      name: 'بلوزة كاجوال',
      slug: 'casual-blouse',
      description: 'بلوزة مريحة للاستخدام اليومي',
      price: 180.00,
      sku: 'WOMEN-BLOUSE-001',
      stock: 40,
      images: [
        '/images/products/women-blouse-1.jpg'
      ],
      categoryId: womenCategory.id,
    },
  })

  // =======================
  // إنشاء منتجات الأطفال
  // =======================
  
  const product5 = await prisma.product.upsert({
    where: { slug: 'kids-t-shirt' },
    update: {},
    create: {
      name: 'تيشيرت أطفال',
      slug: 'kids-t-shirt',
      description: 'تيشيرت مريح وملون للأطفال',
      price: 75.00,
      sku: 'KIDS-TSHIRT-001',
      stock: 60,
      images: [
        '/images/products/kids-tshirt-1.jpg'
      ],
      categoryId: kidsCategory.id,
    },
  })

  console.log('✅ تم إنشاء المنتجات')

  // =======================
  // إنشاء متغيرات المنتجات (المقاسات والألوان)
  // =======================
  
  // متغيرات القميص الأبيض
  await prisma.productVariant.createMany({
    data: [
      {
        productId: product1.id,
        size: 'S',
        color: 'أبيض',
        stock: 10,
        sku: 'MEN-SHIRT-001-S-WHITE',
      },
      {
        productId: product1.id,
        size: 'M',
        color: 'أبيض',
        stock: 15,
        sku: 'MEN-SHIRT-001-M-WHITE',
      },
      {
        productId: product1.id,
        size: 'L',
        color: 'أبيض',
        stock: 15,
        sku: 'MEN-SHIRT-001-L-WHITE',
      },
      {
        productId: product1.id,
        size: 'XL',
        color: 'أبيض',
        stock: 10,
        sku: 'MEN-SHIRT-001-XL-WHITE',
      },
    ],
  })

  // متغيرات بنطال الجينز
  await prisma.productVariant.createMany({
    data: [
      {
        productId: product2.id,
        size: '30',
        color: 'أزرق داكن',
        stock: 8,
        sku: 'MEN-JEANS-001-30-DARKBLUE',
      },
      {
        productId: product2.id,
        size: '32',
        color: 'أزرق داكن',
        stock: 10,
        sku: 'MEN-JEANS-001-32-DARKBLUE',
      },
      {
        productId: product2.id,
        size: '34',
        color: 'أزرق داكن',
        stock: 8,
        sku: 'MEN-JEANS-001-34-DARKBLUE',
      },
      {
        productId: product2.id,
        size: '36',
        color: 'أزرق داكن',
        stock: 4,
        sku: 'MEN-JEANS-001-36-DARKBLUE',
      },
    ],
  })

  // متغيرات الفستان
  await prisma.productVariant.createMany({
    data: [
      {
        productId: product3.id,
        size: 'S',
        color: 'أسود',
        stock: 5,
        sku: 'WOMEN-DRESS-001-S-BLACK',
      },
      {
        productId: product3.id,
        size: 'M',
        color: 'أسود',
        stock: 10,
        sku: 'WOMEN-DRESS-001-M-BLACK',
      },
      {
        productId: product3.id,
        size: 'L',
        color: 'أسود',
        stock: 8,
        sku: 'WOMEN-DRESS-001-L-BLACK',
      },
      {
        productId: product3.id,
        size: 'S',
        color: 'أحمر',
        stock: 2,
        sku: 'WOMEN-DRESS-001-S-RED',
      },
    ],
  })

  console.log('✅ تم إنشاء متغيرات المنتجات')

  // =======================
  // إنشاء عناوين تجريبية
  // =======================
  
  await prisma.address.create({
    data: {
      userId: customer1.id,
      firstName: 'أحمد',
      lastName: 'محمد',
      address1: 'شارع الملك فهد، حي النخيل',
      city: 'الرياض',
      state: 'الرياض',
      zipCode: '12345',
      country: 'السعودية',
      phone: '+966501234567',
      isDefault: true,
    },
  })

  await prisma.address.create({
    data: {
      userId: customer2.id,
      firstName: 'سارة',
      lastName: 'علي',
      address1: 'شارع التحلية، حي السلامة',
      city: 'جدة',
      state: 'مكة المكرمة',
      zipCode: '23456',
      country: 'السعودية',
      phone: '+966507654321',
      isDefault: true,
    },
  })

  console.log('✅ تم إنشاء العناوين')

  // =======================
  // إنشاء تقييمات تجريبية
  // =======================
  
  await prisma.review.createMany({
    data: [
      {
        userId: customer1.id,
        productId: product1.id,
        rating: 5,
        title: 'منتج ممتاز',
        comment: 'قميص عالي الجودة وخامة رائعة',
      },
      {
        userId: customer2.id,
        productId: product1.id,
        rating: 4,
        title: 'راضية عن المنتج',
        comment: 'قميص جميل ولكن التوصيل كان متأخر قليلاً',
      },
      {
        userId: customer1.id,
        productId: product3.id,
        rating: 5,
        title: 'فستان رائع',
        comment: 'فستان أنيق جداً ومناسب للمناسبات',
      },
    ],
  })

  console.log('✅ تم إنشاء التقييمات')

  console.log('🎉 تم إنشاء جميع البيانات التجريبية بنجاح!')
  
  // عرض ملخص البيانات المُنشأة
  const usersCount = await prisma.user.count()
  const categoriesCount = await prisma.category.count()
  const productsCount = await prisma.product.count()
  const variantsCount = await prisma.productVariant.count()
  const addressesCount = await prisma.address.count()
  const reviewsCount = await prisma.review.count()

  console.log('\n📊 ملخص البيانات:')
  console.log(`👥 المستخدمين: ${usersCount}`)
  console.log(`📁 الفئات: ${categoriesCount}`)
  console.log(`🛍️ المنتجات: ${productsCount}`)
  console.log(`🎨 متغيرات المنتجات: ${variantsCount}`)
  console.log(`📍 العناوين: ${addressesCount}`)
  console.log(`⭐ التقييمات: ${reviewsCount}`)
}

// تنفيذ الدالة الرئيسية
main()
  .catch((e) => {
    console.error('❌ خطأ في إنشاء البيانات التجريبية:', e)
    process.exit(1)
  })
  .finally(async () => {
    // إغلاق الاتصال بقاعدة البيانات
    await prisma.$disconnect()
  })

from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

def add_sample_products():
    # الاتصال بقاعدة البيانات
    mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce')
    client = MongoClient(mongo_uri)
    db = client['ecommerce']
    
    # منتجات الإلكترونيات
    electronics_products = [
        {
            "name": "هاتف ذكي iPhone 15 Pro",
            "description": "أحدث هاتف من آيفون مع كاميرا احترافية ومعالج A17 Pro.اشة Super Retina XDR",
            "price": 4500,
            "old_price": 5000,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400",
            "featured": True,
            "rating": 4.8,
            "stock": 25,
            "brand": "Apple",
            "specs": {
                "storage": "256GB",
                "camera": "48MP",
                "battery": "3270mAh"
            }
        },
        {
            "name": "لابتوب Dell XPS 15",
            "description": "لابتوب احترافي للعمل والإبداع بشاشة 15 بوصة ومعالج Intel Core i7 من الجيل الثاني عشر",
            "price": 8500,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400",
            "featured": True,
            "rating": 4.6,
            "stock": 15,
            "brand": "Dell",
            "specs": {
                "processor": "Intel Core i7-12700H",
                "ram": "16GB",
                "storage": "512GB SSD"
            }
        },
        {
            "name": "سماعات Sony WH-1000XM5",
            "description": "سماعات لاسلكية بإلغاء ضوضاء احترافي وجودة صوت استثنائية",
            "price": 1200,
            "old_price": 1500,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400",
            "featured": False,
            "rating": 4.7,
            "stock": 40,
            "brand": "Sony",
            "specs": {
                "battery_life": "30 hours",
                "noise_cancellation": "Active Noise Cancellation",
                "connectivity": "Bluetooth 5.2"
            }
        },
        {
            "name": "كاميرا Canon EOS R6",
            "description": "كاميرا رقمية احترافية بدقة 45 ميجابكسل ومستشعر CMOS بحجم كامل",
            "price": 12000,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400",
            "featured": True,
            "rating": 4.9,
            "stock": 8,
            "brand": "Canon",
            "specs": {
                "megapixels": "45MP",
                "video_quality": "8K RAW",
                "autofocus": "Dual Pixel CMOS AF"
            }
        },
        {
            "name": "ساعة Apple Watch Series 9",
            "description": "ساعة ذكية بشاشة Retina LTPO OLED ومستشعرات صحية متقدمة",
            "price": 1800,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1544117519-31a4b719223d?w=400",
            "featured": False,
            "rating": 4.5,
            "stock": 30,
            "brand": "Apple",
            "specs": {
                "display": "Always-On Retina",
                "health_features": "ECG, Blood Oxygen, Temperature",
                "battery": "18 hours"
            }
        }
    ]
    
    # منتجات الملابس
    clothing_products = [
        {
            "name": "قميص كاجوال قطن",
            "description": "قميص مريح من القطن العضوي مناسب لكل المناسبات",
            "price": 120,
            "old_price": 180,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1596755094514-f87e34006b22?w=400",
            "featured": True,
            "rating": 4.3,
            "stock": 100,
            "brand": "Zara",
            "sizes": ["S", "M", "L", "XL"],
            "colors": ["أبيض", "أسود", "أزرق", "رمادي"]
        },
        {
            "name": "جينز أسود كلاسيكي",
            "description": "بنطال جينز عالي الجودة مع قصة حديثة ومريحة",
            "price": 250,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1542271021-f75047206d20?w=400",
            "featured": True,
            "rating": 4.4,
            "stock": 80,
            "brand": "Levi's",
            "sizes": ["28", "30", "32", "34", "36"],
            "colors": ["أسود", "أزرق داكن"]
        },
        {
            "name": "بلوفر شتوي",
            "description": "بلوفر دافئ من الصوف الميريروس مناسب للطقس البارد",
            "price": 350,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1591047139860-8092ba114764?w=400",
            "featured": False,
            "rating": 4.6,
            "stock": 50,
            "brand": "H&M",
            "sizes": ["S", "M", "L", "XL"],
            "colors": ["رمادي", "أسود", "أزرق"]
        },
        {
            "name": "فستان سهرة",
            "description": "فستان أنيق للمؤتمرات والمناسبات الخاصة",
            "price": 450,
            "old_price": 600,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1595341888016-a392ef81b8de?w=400",
            "featured": True,
            "rating": 4.7,
            "stock": 30,
            "brand": "Mango",
            "sizes": ["XS", "S", "M", "L"],
            "colors": ["أحمر", "أسود", "أزرق"]
        },
        {
            "name": "حذاء رياضي",
            "description": "حذاء مريح للجري والمشي بتقنية دعم القدم",
            "price": 400,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=400",
            "featured": False,
            "rating": 4.5,
            "stock": 60,
            "brand": "Nike",
            "sizes": ["38", "39", "40", "41", "42", "43", "44"],
            "colors": ["أسود", "أبيض", "أحمر"]
        }
    ]
    
    # منتجات الكتب
    books_products = [
        {
            "name": "البرمجة بلغة بايثون",
            "description": "دليل شامل لتعلم برمجة بايثون للمبتدئين والمتقدمين",
            "price": 80,
            "old_price": 100,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400",
            "featured": True,
            "rating": 4.8,
            "stock": 200,
            "author": "د. أحمد محمد",
            "pages": 450,
            "publisher": "دار النشر العربية",
            "isbn": "978-3-16-148410-0"
        },
        {
            "name": "فن الحرب",
            "description": "كتاب كلاسيكي عن الاستراتيجيات العسكرية وتطبيقاتها في الأعمال",
            "price": 60,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1629992101753-36d3649f7e1b?w=400",
            "featured": True,
            "rating": 4.7,
            "stock": 150,
            "author": "سون تزو",
            "pages": 280,
            "publisher": "مكتبة العصر",
            "isbn": "978-3-16-148411-0"
        },
        {
            "name": "الذكاء الاصطناعي للمبتدئين",
            "description": "مقدمة سهلة الفهم لمفاهيم الذكاء الاصطناعي وتطبيقاته",
            "price": 90,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=400",
            "featured": False,
            "rating": 4.5,
            "stock": 120,
            "author": "د. فاطمة علي",
            "pages": 320,
            "publisher": "دار المعرفة",
            "isbn": "978-3-16-148412-0"
        },
        {
            "name": "رواية الأيام",
            "description": "رواية أدبية رائعة عن الحياة والتحديات",
            "price": 50,
            "old_price": 70,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400",
            "featured": True,
            "rating": 4.6,
            "stock": 180,
            "author": "محمد عبد الله",
            "pages": 400,
            "publisher": "دار الحديث",
            "isbn": "978-3-16-148413-0"
        },
        {
            "name": "التسويق الرقمي",
            "description": "دليل شامل لأحدث استراتيجيات التسويق الرقمي",
            "price": 85,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=400",
            "featured": False,
            "rating": 4.4,
            "stock": 100,
            "author": "د. سارة أحمد",
            "pages": 350,
            "publisher": "دار التجارة",
            "isbn": "978-3-16-148414-0"
        }
    ]
    
    # منتجات الأثاث
    furniture_products = [
        {
            "name": "أريكة كلاسيكية",
            "description": "أريكة فاخرة من الجلد الطبيعي تتسع لـ 5 أشخاص",
            "price": 3500,
            "old_price": 4500,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1555041469-a2e422d492d4?w=400",
            "featured": True,
            "rating": 4.7,
            "stock": 15,
            "brand": "IKEA",
            "dimensions": "220x90x80 سم",
            "material": "جلد طبيعي",
            "color": "بني"
        },
        {
            "name": "طاولة طعام خشبية",
            "description": "طاولة طعام من خشب البلوط الصلب تتسع لـ 6 أشخاص",
            "price": 1800,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1533090368676-1fd25485db88?w=400",
            "featured": True,
            "rating": 4.5,
            "stock": 20,
            "brand": "Home Center",
            "dimensions": "180x90x75 سم",
            "material": "خشب بلوط",
            "color": "بني فاتح"
        },
        {
            "name": "سرير مزدوج",
            "description": "سرير مريح مع مرتبة عالية الجودة وأدراج تخزين",
            "price": 2200,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1505691938895-1758d7feb511?w=400",
            "featured": False,
            "rating": 4.6,
            "stock": 25,
            "brand": "Sleep Well",
            "dimensions": "200x160x120 سم",
            "material": "خشب متين",
            "color": "أبيض"
        },
        {
            "name": "خزانة كتب",
            "description": "خزانة كتب عصرية مع أرفف زجاجية وأبواب خشبية",
            "price": 1200,
            "old_price": 1500,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1594026112284-02bb6fb3c573?w=400",
            "featured": True,
            "rating": 4.4,
            "stock": 30,
            "brand": "IKEA",
            "dimensions": "180x35x200 سم",
            "material": "خشب صنوبر",
            "color": "أبيض"
        },
        {
            "name": "مكتب عمل",
            "description": "مكتب عمل عملي مع أدراج ومساحة للكمبيوتر",
            "price": 800,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1524758631624-e2720545855d?w=400",
            "featured": False,
            "rating": 4.3,
            "stock": 40,
            "brand": "Office Plus",
            "dimensions": "140x70x75 سم",
            "material": "خشب هندب",
            "color": "أسود"
        }
    ]
    
    # منتجات مميزة
    featured_products = [
        {
            "name": "تلفزيون Samsung 65 بوصة 4K",
            "description": "تلفزيون ذكي بشاشة QLED وتقنية HDR10+",
            "price": 3500,
            "old_price": 4200,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1593784991095-a205469a3509?w=400",
            "featured": True,
            "rating": 4.8,
            "stock": 20,
            "brand": "Samsung",
            "special_offer": "شحن مجاني + ضمان سنتين"
        },
        {
            "name": "ساعة Rolex Submariner",
            "description": "ساعة فاخرة مقاومة للماء حتى 300 متر",
            "price": 25000,
            "category": "إلكترونيات",
            "image_url": "https://images.unsplash.com/photo-1523170335962-b041a8d9a5d9?w=400",
            "featured": True,
            "rating": 5.0,
            "stock": 5,
            "brand": "Rolex",
            "special_offer": "صندوق هدية مجاني"
        },
        {
            "name": "بدلة رسمية كاملة",
            "description": "بدلة رسمية مصنوعة من الصوف الإيطالي الفاخر",
            "price": 1200,
            "old_price": 1800,
            "category": "ملابس",
            "image_url": "https://images.unsplash.com/photo-1618354691373-d851c3c3a9e2?w=400",
            "featured": True,
            "rating": 4.9,
            "stock": 10,
            "brand": "Hugo Boss",
            "special_offer": "تعديل مجاني"
        },
        {
            "name": "مجموعة كتب الأدب الكلاسيكي",
            "description": "مجموعة مختارة من أفضل الأعمال الأدبية العالمية",
            "price": 300,
            "old_price": 450,
            "category": "كتب",
            "image_url": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400",
            "featured": True,
            "rating": 4.7,
            "stock": 50,
            "special_offer": "توصيل مجاني"
        },
        {
            "name": "طقم غرفة نوم كامل",
            "description": "طقم غرفة نوم فاخر يشمل السرير وخزانة وكونسول",
            "price": 4500,
            "old_price": 6000,
            "category": "أثاث",
            "image_url": "https://images.unsplash.com/photo-1616594039964-ae9021a400a0?w=400",
            "featured": True,
            "rating": 4.8,
            "stock": 8,
            "brand": "Luxury Home",
            "special_offer": "تجميع وتوصيل مجاني"
        }
    ]
    
    # دمج جميع المنتجات
    all_products = electronics_products + clothing_products + books_products + furniture_products + featured_products
    
    # إضافة المنتجات إلى قاعدة البيانات
    products_collection = db['products']
    
    # حذف المنتجات القديمة إذا وجدت
    products_collection.delete_many({})
    
    # إضافة المنتجات الجديدة
    result = products_collection.insert_many(all_products)
    
    print(f"تم إضافة {len(result.inserted_ids)} منتج بنجاح!")
    print(f"- {len(electronics_products)} منتج إلكترونيات")
    print(f"- {len(clothing_products)} منتج ملابس")
    print(f"- {len(books_products)} منتج كتب")
    print(f"- {len(furniture_products)} منتج أثاث")
    print(f"- {len(featured_products)} منتج مميز")
    
    # إغلاق الاتصال
    client.close()

if __name__ == "__main__":
    add_sample_products()

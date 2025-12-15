# متجر إلكتروني احترافي (Flask + Vue 3 + TypeScript + Tailwind CSS)

هذا المشروع يمثل متجراً إلكترونياً كاملاً مبنياً باستخدام أحدث التقنيات وأفضل الممارسات في تطوير الويب. يتكون المشروع من واجهة خلفية (Backend) قوية مبنية بـ Flask و Python، وواجهة أمامية (Frontend) ديناميكية وجميلة مبنية بـ Vue 3 و TypeScript و Tailwind CSS. كما يدعم المشروع النشر باستخدام Docker Compose لسهولة الإدارة والتشغيل.

## التقنيات المستخدمة

**الواجهة الخلفية (Backend):**
-   **Flask:** إطار عمل ويب خفيف الوزن ومرن لبناء واجهات برمجة التطبيقات (APIs).
-   **Python:** لغة البرمجة الأساسية للواجهة الخلفية.
-   **PyMongo:** للاتصال والتفاعل مع قاعدة بيانات MongoDB.
-   **Flask-Cors:** للتعامل مع طلبات CORS من الواجهة الأمامية.
-   **PyJWT:** لإدارة مصادقة المستخدمين باستخدام JSON Web Tokens (JWT).
-   **Werkzeug:** لأمان كلمات المرور.
-   **Gunicorn:** خادم WSGI للإنتاج.

**الواجهة الأمامية (Frontend):**
-   **Vue 3:** إطار عمل Progressive JavaScript لبناء واجهات المستخدم التفاعلية.
-   **TypeScript:** لغة برمجة توفر كتابة قوية (Type safety) لتحسين جودة الشيفرة وقابلية صيانتها.
-   **Tailwind CSS:** إطار عمل CSS قائم على الفئات (Utility-first) لتصميم واجهة مستخدم سريعة وجميلة ومتجاوبة.
-   **Pinia:** مكتبة لإدارة الحالة (State Management) الموصى بها لـ Vue 3.
-   **Vue Router:** لإدارة التنقل داخل التطبيق.
-   **Vite:** أداة بناء سريعة ومُحسّنة لتطوير الواجهة الأمامية.

**البيئة والنشر:**
-   **Docker:** لتهيئة بيئة تطوير ونشر متسقة ومعزولة.
-   **Docker Compose:** لتنسيق وتشغيل الخدمات المتعددة (الواجهة الخلفية، الواجهة الأمامية، قاعدة البيانات).
-   **Nginx:** خادم ويب لتقديم ملفات الواجهة الأمامية الساكنة وعمل بروكسي لطلبات الـ API.
-   **MongoDB:** قاعدة بيانات NoSQL مرنة لتخزين بيانات المنتجات، المستخدمين، الطلبات، إلخ.

## هيكل المشروع

```
ecommerce/
├── backend/                  # الواجهة الخلفية (Flask)
│   ├── app/                  # منطق التطبيق (مسارات، نماذج، تهيئة)
│   │   ├── __init__.py       # تهيئة تطبيق Flask
│   │   ├── routes.py         # تعريف نقاط نهاية الـ API
│   │   ├── models.py         # نماذج قاعدة البيانات (MongoDB)
│   │   └── config.py         # إعدادات التطبيق
│   ├── venv/                 # البيئة الافتراضية (للتشغيل المحلي)
│   ├── requirements.txt      # تبعيات بايثون
│   ├── .env                  # متغيرات البيئة (سرية)
│   ├── wsgi.py               # نقطة دخول Gunicorn
│   ├── Dockerfile            # ملف Docker لبناء صورة الواجهة الخلفية
│   └── seed_db.py            # سكريبت لملء قاعدة البيانات ببيانات تجريبية
├── frontend/                 # الواجهة الأمامية (Vue 3, TypeScript, Tailwind CSS)
│   ├── public/               # الملفات العامة (مثل شعار المتجر)
│   │   └── logo.png
│   ├── src/                  # شيفرة المصدر لـ Vue
│   │   ├── main.ts           # نقطة دخول تطبيق Vue
│   │   ├── App.vue           # المكون الرئيسي للتطبيق
│   │   ├── components/       # المكونات القابلة لإعادة الاستخدام (مثل ProductCard)
│   │   │   └── ProductCard.vue
│   │   ├── assets/           # الأصول (مثل ملفات CSS لـ Tailwind)
│   │   │   └── index.css
│   │   ├── router/           # إعدادات Vue Router
│   │   │   └── index.ts
│   │   ├── stores/           # مخازن Pinia لإدارة الحالة
│   │   │   ├── user.ts       # لإدارة حالة المستخدم (مصادقة، بيانات)
│   │   │   ├── cart.ts       # لإدارة حالة سلة التسوق
│   │   │   └── message.ts    # لإدارة رسائل التنبيه/الإشعارات
│   │   └── views/            # مكونات الصفحات (مثل HomeView, ProductsView)
│   │       ├── HomeView.vue
│   │       ├── ProductsView.vue
│   │       ├── ProductDetailView.vue
│   │       ├── CartView.vue
│   │       ├── LoginView.vue
│   │       ├── RegisterView.vue
│   │       ├── AdminPanel.vue
│   │       └── NotFoundView.vue
│   ├── package.json          # تبعيات Node.js
│   ├── tsconfig.json         # إعدادات TypeScript
│   ├── vite.config.ts        # إعدادات Vite
│   ├── tailwind.config.ts    # إعدادات Tailwind CSS
│   ├── Dockerfile.prod       # ملف Docker لبناء صورة الواجهة الأمامية للإنتاج
│   └── nginx.conf            # ملف تهيئة Nginx لتقديم الواجهة الأمامية وعمل بروكسي
├── docker-compose.yml        # تنسيق خدمات Docker
├── .gitignore                # تجاهل الملفات غير الضرورية في Git
└── README.md                 # هذا الملف
```

## كيفية التشغيل (محلياً)

لتشغيل المشروع محلياً، ستحتاج إلى تثبيت Python، Node.js، و MongoDB على جهازك.

### 1. تشغيل قاعدة بيانات MongoDB (إذا لم تكن تعمل بالفعل)

إذا لم يكن لديك MongoDB يعمل محلياً، يمكنك تشغيله بسهولة باستخدام Docker:

1.  **تأكد من تثبيت Docker.**
2.  **شغل حاوية MongoDB:**
    ```bash
    docker run --name mongodb_ecommerce -p 27017:27017 -d mongo
    ```
    (إذا كنت ستستخدم Docker Compose للتشغيل الكامل لاحقاً، فلا داعي لتشغيلها يدوياً الآن.)

### 2. تهيئة وتعبئة قاعدة البيانات (مرة واحدة)

1.  **انتقل إلى مجلد الواجهة الخلفية:**
    ```bash
    cd ecommerce/backend
    ```
2.  **إنشاء وتفعيل بيئة بايثون افتراضية:**
    ```bash
    python -m venv venv
    # لنظام التشغيل Linux/macOS
    source venv/bin/activate
    # لنظام التشغيل Windows (PowerShell)
    .\venv\Scripts\Activate.ps1
    # لنظام التشغيل Windows (CMD)
    .\venv\Scripts\activate.bat
    ```
3.  **تثبيت تبعيات بايثون:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **إعداد متغيرات البيئة:**
    أنشئ ملف `.env` في مجلد `ecommerce/backend/` وأضف المتغيرات التالية (يمكنك تغيير القيم):
    ```env
    SECRET_KEY=your_very_secure_and_unique_secret_key_for_jwt_and_flask_sessions
    MONGO_URI=mongodb://localhost:27017/ecommerce_db
    MONGO_DB_NAME=ecommerce_db
    ```
5.  **تعبئة قاعدة البيانات ببيانات تجريبية:**
    ```bash
    python seed_db.py
    ```
    (ستقوم هذه الخطوة بحذف أي بيانات سابقة في جداول المنتجات والمستخدمين والطلبات، ثم إضافة بيانات جديدة).

### 3. تشغيل الواجهة الخلفية (Backend)

1.  **تأكد أنك في مجلد `ecommerce/backend` وأن البيئة الافتراضية مفعلة.**
2.  **شغل خادم Flask:**
    ```bash
    flask run --host=0.0.0.0 --port=5000
    ```
    (سيتم تشغيل الخادم على `http://localhost:5000`)

### 4. تشغيل الواجهة الأمامية (Frontend)

1.  **انتقل إلى مجلد الواجهة الأمامية:**
    ```bash
    cd ecommerce/frontend
    ```
2.  **تثبيت تبعيات Node.js (إذا لم تكن مثبتة بالفعل):**
    ```bash
    npm install
    ```
3.  **تشغيل خادم تطوير Vue:**
    ```bash
    npm run dev
    ```
    (سيتم تشغيل الواجهة الأمامية على `http://localhost:5173` افتراضياً، وستقوم بعمل بروكسي لطلبات الـ API إلى الواجهة الخلفية على 5000).

## كيفية التشغيل (باستخدام Docker Compose)

هذه هي الطريقة الموصى بها لتشغيل المشروع في بيئة متسقة ومعزولة. ستحتاج إلى تثبيت Docker و Docker Compose.

1.  **انتقل إلى مجلد المشروع الرئيسي (حيث يوجد `docker-compose.yml`):**
    ```bash
    cd ecommerce
    ```
2.  **إعداد متغيرات البيئة لـ Docker Compose:**
    أنشئ ملف `.env` في مجلد `ecommerce/` الرئيسي (بجانب `docker-compose.yml`) وأضف المتغيرات التالية:
    ```env
    SECRET_KEY=your_very_secure_and_unique_secret_key_for_jwt_and_flask_sessions
    MONGO_URI=mongodb://mongo:27017/ecommerce_db
    MONGO_DB_NAME=ecommerce_db
    ```
    ملاحظة: هذه المتغيرات سيتم استخدامها من قبل `docker-compose.yml` و`Dockerfile` الخاص بالخلفية.

3.  **بناء وتشغيل جميع الخدمات:**
    ```bash
    docker-compose up --build -d
    ```
    -   `--build`: يقوم ببناء صور Docker للواجهتين الخلفية والأمامية.
    -   `-d`: يشغل الخدمات في الخلفية (detached mode).

4.  **تعبئة قاعدة البيانات في بيئة Docker (مرة واحدة بعد التشغيل الأول):**
    بعد تشغيل Docker Compose لأول مرة، ستحتاج إلى تعبئة قاعدة البيانات.
    ```bash
    docker-compose exec backend python seed_db.py
    ```
    (سيقوم هذا بتشغيل سكريبت `seed_db.py` داخل حاوية الواجهة الخلفية).

5.  **الوصول إلى التطبيق:**
    بمجرد أن تكون الحاويات قيد التشغيل وقاعدة البيانات معبأة، يمكنك الوصول إلى الواجهة الأمامية على:
    `http://localhost`

6.  **إيقاف الخدمات:**
    ```bash
    docker-compose down
    ```
    (سيوقف ويزيل الحاويات والشبكات التي أنشأها Docker Compose. البيانات في `mongo_data` ستبقى في Docker Volumes.)

// src/types/express/index.d.ts
// هذا الملف مخصص لتوسيع كائنات Express (مثل Request) بإضافة خصائص مخصصة.

// يجب أن يتم وضع هذا الكود داخل كتلة declare global لتوسيع Typescript's global namespace
// وتحديداً توسيع وحدة 'express-serve-static-core' التي تستخدمها Express.
declare global {
  namespace Express {
    // قم بتوسيع الواجهة Request لإضافة خاصية 'user'.
    // هذا يسمح لنا بتخزين معلومات المستخدم (مثل معرف المستخدم) على كائن الطلب
    // بعد نجاح المصادقة بواسطة الـ middleware.
    interface Request {
      user?: { // خاصية اختيارية، قد لا تكون موجودة إذا لم تتم المصادقة على الطلب
        id: string; // معرف المستخدم (معرف فريد عادةً ما يكون UUID أو عدد صحيح)
      };
    }
  }
}
// لا توجد عبارة تصدير هنا، لأن هذا الملف يهدف إلى تعديل التعريفات العالمية مباشرةً.
// يجب على محرر TypeScript (مثل VS Code) التعرف على هذا تلقائيًا.

export interface JwtPayload {
  id: number;                  // ✅ الاسم الموحد داخل JWT وكل المشروع
  email: string;
  role: 'user' | 'admin';      // يمكنك إضافة أدوار أخرى لاحقًا
}


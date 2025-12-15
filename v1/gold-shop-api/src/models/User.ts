import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn, UpdateDateColumn, BeforeInsert, BeforeUpdate } from 'typeorm';
import { IsEmail, IsNotEmpty, MinLength, IsEnum, IsOptional, IsPhoneNumber } from 'class-validator';
import bcrypt from 'bcryptjs';
import { UserRole } from '../types';

@Entity('users')
export class User {
  @PrimaryGeneratedColumn('uuid')
  id!: number; // إضافة !

  @Column({ unique: true })
  @IsEmail({}, { message: 'يجب أن يكون البريد الإلكتروني صالحاً' })
  email!: string; // إضافة !

  @Column()
  @IsNotEmpty({ message: 'كلمة المرور مطلوبة' })
  @MinLength(6, { message: 'كلمة المرور يجب أن تكون 6 أحرف على الأقل' })
  password!: string; // إضافة !

  @Column({ name: 'first_name' })
  @IsNotEmpty({ message: 'الاسم الأول مطلوب' })
  firstName!: string; // إضافة !

  @Column({ name: 'last_name' })
  @IsNotEmpty({ message: 'الاسم الأخير مطلوب' })
  lastName!: string; // إضافة !

  @Column({ nullable: true })
  @IsOptional()
  @IsPhoneNumber('SA', { message: 'رقم الهاتف غير صالح' })
  phone?: string; // هذا optional لذلك لا يحتاج !

  @Column({ type: 'jsonb', nullable: true })
  address?: {
    street: string;
    city: string;
    state: string;
    zipCode: string;
    country: string;
  }; // هذا optional لذلك لا يحتاج !

  @Column({
    type: 'enum',
    enum: UserRole,
    default: UserRole.CUSTOMER
  })
  @IsEnum(UserRole, { message: 'دور المستخدم غير صالح' })
  role!: UserRole; // إضافة !

  @Column({ name: 'is_verified', default: false })
  isVerified!: boolean; // إضافة !

  @Column({ name: 'is_active', default: true })
  isActive!: boolean; // إضافة !

  @CreateDateColumn({ name: 'created_at' })
  createdAt!: Date; // إضافة !

  @UpdateDateColumn({ name: 'updated_at' })
  updatedAt!: Date; // إضافة !

  @Column({ name: 'last_login', nullable: true })
  lastLogin?: Date; // هذا optional لذلك لا يحتاج !

  
  // ✅ تشفير كلمة المرور قبل الإدخال أو التحديث
  @BeforeInsert()
  @BeforeUpdate()
  async hashPassword() {
    if (this.password && !this.password.startsWith('$2b$')) {
      this.password = await bcrypt.hash(this.password, 12);
    }
  }

  // مقارنة كلمة المرور
  async comparePassword(candidatePassword: string): Promise<boolean> {
    return bcrypt.compare(candidatePassword, this.password);
  }

  // إخفاء كلمة المرور عند التحويل إلى JSON
  toJSON() {
    const { password, ...userWithoutPassword } = this;
    return userWithoutPassword;
  }
}

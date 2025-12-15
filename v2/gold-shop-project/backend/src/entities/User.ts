// src/entities/User.ts

import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn, UpdateDateColumn } from 'typeorm';
// تأكد من استيراد كل هذه العناصر بشكل صحيح
import { IsEmail, Length, IsEnum, IsBoolean, IsString, IsOptional, IsDateString, ValidateNested } from 'class-validator';
import { Type } from 'class-transformer'; // هذا مهم جدًا للـ @Type(() => Address)

// تعريف الـ Enum للأدوار.
export enum UserRole {
    CUSTOMER = 'customer',
    ADMIN = 'admin',
    SUPPLIER = 'supplier',
}

// فئة Address: يجب أن تكون exportable
export class Address {
    @Column({ nullable: true })
    @IsOptional()
    @IsString()
    street!: string;

    @Column({ nullable: true })
    @IsOptional()
    @IsString()
    city!: string;

    @Column({ nullable: true })
    @IsOptional()
    @IsString()
    state!: string;

    @Column({ nullable: true })
    @IsOptional()
    @IsString()
    zipCode!: string;

    @Column({ nullable: true })
    @IsOptional()
    @IsString()
    country!: string;
}

@Entity()
export class User {
    @PrimaryGeneratedColumn('uuid')
    id!: string;

    @Column({ unique: true })
    @IsEmail({}, { message: 'Please provide a valid email address' })
    @Length(5, 255, { message: 'Email must be between 5 and 255 characters long' })
    email!: string;

    @Column()
    @Length(8, 255, { message: 'Password must be at least 8 characters long' })
    password!: string;

    @Column()
    @IsString({ message: 'First name must be a string' })
    @Length(2, 50, { message: 'First name must be between 2 and 50 characters long' })
    firstName!: string;

    @Column()
    @IsString({ message: 'Last name must be a string' })
    @Length(2, 50, { message: 'Last name must be between 2 and 50 characters long' })
    lastName!: string;

    @Column({ nullable: true })
    @IsOptional()
    @IsString({ message: 'Phone must be a string' })
    @Length(7, 20, { message: 'Phone number must be between 7 and 20 characters long' })
    phone!: string;

    // تأكد من أن هذه الديكورات موجودة وصحيحة
    @Column(() => Address)
    @IsOptional()
    @ValidateNested()
    @Type(() => Address) // هذا بالغ الأهمية لـ class-transformer
    address!: Address;

    @Column({
        type: 'enum',
        enum: UserRole,
        default: UserRole.CUSTOMER, // القيمة الافتراضية
    })
    @IsEnum(UserRole, { message: 'Invalid user role' }) // التحقق من صحة Enum
    role!: UserRole;

    @Column({ default: false }) // القيمة الافتراضية
    @IsBoolean({ message: 'Is verified must be a boolean' }) // التحقق من صحة Boolean
    isVerified!: boolean;

    @CreateDateColumn()
    @IsDateString() // تم إزالة الـ message هنا بناءً على حلول سابقة
    createdAt!: Date;

    @UpdateDateColumn()
    @IsDateString() // تم إزالة الـ message هنا بناءً على حلول سابقة
    updatedAt!: Date;

    @Column({ type: 'timestamp', nullable: true })
    @IsOptional()
    @IsDateString() // تم إزالة الـ message هنا بناءً على حلول سابقة
    lastLogin!: Date;
}

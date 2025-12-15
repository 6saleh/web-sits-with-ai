// src/models/productModel.ts
// Similar to userModel.ts, this is a conceptual placeholder.
// Product schema is defined in prisma/schema.prisma.

export interface IProduct {
    id: number;
    name: string;
    description?: string;
    price: number;
    stock: number;
    imageUrl?: string;
    createdAt: Date;
    updatedAt: Date;
}

// src/models/userModel.ts
// This file is a conceptual placeholder. With Prisma, your models are defined in prisma/schema.prisma.
// The Prisma client (imported from @prisma/client) provides the actual interaction.

// You might define an interface here if you want a type separate from Prisma's generated types,
// or if you want to explicitly declare what properties a user object should have when passed around.
export interface IUser {
    id: string;
    name: string;
    email: string;
    // password should not be directly exposed outside authentication context
    createdAt: Date;
    updatedAt: Date;
}

// In Prisma, you interact directly with the 'prisma.user' client,
// so no separate class/export is typically needed here.

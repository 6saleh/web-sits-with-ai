export enum UserRole {
  CUSTOMER = 'customer',
  ADMIN = 'admin',
  SUPPLIER = 'supplier'
}

export enum ProductCategory {
  RINGS = 'rings',
  NECKLACES = 'necklaces',
  BRACELETS = 'bracelets',
  EARRINGS = 'earrings',
  SETS = 'sets'
}

export enum OrderStatus {
  PENDING = 'pending',
  CONFIRMED = 'confirmed',
  PROCESSING = 'processing',
  SHIPPED = 'shipped',
  DELIVERED = 'delivered',
  CANCELLED = 'cancelled'
}

export interface JwtPayload {
  userId: string;
  email: string;
  role: UserRole;
  iat?: number;
  exp?: number;
}

export interface ApiResponse<T = any> {
  success: boolean;
  message: string;
  data?: T;
  error?: string;
}

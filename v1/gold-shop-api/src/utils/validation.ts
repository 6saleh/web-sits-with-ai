import { validate, ValidationError } from 'class-validator';
import { Request, Response, NextFunction } from 'express';

export class ValidationHelper {
  static formatValidationErrors(errors: ValidationError[]): string[] {
    const formattedErrors: string[] = [];
    
    errors.forEach(error => {
      if (error.constraints) {
        Object.values(error.constraints).forEach(constraint => {
          formattedErrors.push(constraint);
        });
      }
    });
    
    return formattedErrors;
  }

  static async validateEntity<T extends object>(entity: T): Promise<string[]> {
    const errors = await validate(entity);
    return this.formatValidationErrors(errors);
  }
}

// middleware للتحقق من صحة البيانات
export const validateRequest = (entityClass: any) => {
  return async (req: Request, res: Response, next: NextFunction) => {
    try {
      const entity = Object.assign(new entityClass(), req.body);
      const errors = await ValidationHelper.validateEntity(entity);
      
      if (errors.length > 0) {
        return res.status(400).json({
          success: false,
          message: 'بيانات غير صحيحة',
          errors
        });
      }
      
      next();
    } catch (error) {
      return res.status(500).json({
        success: false,
        message: 'خطأ في التحقق من البيانات',
        error: error instanceof Error ? error.message : 'خطأ غير معروف'
      });
    }
  };
};

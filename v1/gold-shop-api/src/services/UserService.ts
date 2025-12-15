import { UserRepository } from '../repositories/UserRepository';
import { User } from '../models/User';

export class UserService {
  static async createUser(userData: Partial<User>) {
    const newUser = UserRepository.create(userData);
    return await UserRepository.save(newUser);
  }

  static async findByEmail(email: string) {
    return await UserRepository.findOne({ where: { email } });
  }

  static async findById(id: string) {
    return await UserRepository.findOne({ where: { id } });
  }

  static async updateUser(id: string, updateData: Partial<User>) {
    await UserRepository.update({ id }, updateData);
    return this.findById(id);
  }

  static async deleteUser(id: string) {
    return await UserRepository.delete({ id });
  }
}


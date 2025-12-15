'use client';

import { InputHTMLAttributes } from 'react';
import { useFormContext } from 'react-hook-form';

interface FormInputProps extends InputHTMLAttributes<HTMLInputElement> {
  name: string;
  label: string;
}

export default function FormInput({ name, label, type = 'text', ...rest }: FormInputProps) {
  const {
    register,
    formState: { errors },
  } = useFormContext();

  const error = errors[name]?.message as string | undefined;

  return (
    <div className="mb-4">
      <label htmlFor={name} className="block mb-1 font-medium text-gray-700">
        {label}
      </label>
      <input
        id={name}
        type={type}
        {...register(name)}
        {...rest}
        className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring ${
          error ? 'border-red-500 ring-red-300' : 'border-gray-300 ring-indigo-300'
        }`}
      />
      {error && <p className="text-red-500 text-sm mt-1">{error}</p>}
    </div>
  );
}


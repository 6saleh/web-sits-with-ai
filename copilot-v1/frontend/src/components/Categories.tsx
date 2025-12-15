/**
 * Categories section for the homepage.
 */

"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { apiClient, API_ENDPOINTS } from "@/lib/api";
import { Category } from "@/lib/types";

export function Categories() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setIsLoading(true);
        const response = await apiClient.get<Category[]>(API_ENDPOINTS.CATEGORIES.LIST);
        setCategories(response);
      } catch (err) {
        // Fallback to mock data for demo
        setCategories([
          {
            id: '1',
            name: 'Electronics',
            slug: 'electronics',
            description: 'Latest gadgets and electronic devices'
          },
          {
            id: '2', 
            name: 'Clothing',
            slug: 'clothing',
            description: 'Fashion and apparel for all seasons'
          },
          {
            id: '3',
            name: 'Home & Garden',
            slug: 'home-garden',
            description: 'Everything for your home and garden'
          },
          {
            id: '4',
            name: 'Sports & Outdoors',
            slug: 'sports-outdoors', 
            description: 'Gear for active lifestyles'
          },
          {
            id: '5',
            name: 'Books',
            slug: 'books',
            description: 'Literature and educational materials'
          },
          {
            id: '6',
            name: 'Beauty & Health',
            slug: 'beauty-health',
            description: 'Personal care and wellness products'
          }
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchCategories();
  }, []);

  const categoryIcons = {
    'Electronics': '📱',
    'Clothing': '👕', 
    'Home & Garden': '🏠',
    'Sports & Outdoors': '⚽',
    'Books': '📚',
    'Beauty & Health': '💄'
  };

  if (isLoading) {
    return (
      <section className="py-16 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold">Shop by Category</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-6">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="aspect-square bg-gray-200 rounded-lg mb-4"></div>
                <div className="h-4 bg-gray-200 rounded"></div>
              </div>
            ))}
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="py-16 bg-gray-50">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">Shop by Category</h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Explore our diverse range of product categories to find exactly what you need.
          </p>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-6">
          {categories.slice(0, 6).map((category) => (
            <Link 
              key={category.id}
              href={`/categories/${category.slug}`}
              className="group"
            >
              <div className="bg-white rounded-lg p-6 text-center hover:shadow-lg transition-shadow border group-hover:border-primary">
                {/* Category Icon */}
                <div className="text-4xl mb-4">
                  {categoryIcons[category.name as keyof typeof categoryIcons] || '📦'}
                </div>
                
                {/* Category Name */}
                <h3 className="font-semibold mb-2 group-hover:text-primary">
                  {category.name}
                </h3>
                
                {/* Category Description */}
                <p className="text-sm text-muted-foreground line-clamp-2">
                  {category.description}
                </p>
              </div>
            </Link>
          ))}
        </div>

        <div className="text-center mt-12">
          <Link 
            href="/categories" 
            className="inline-flex items-center px-6 py-3 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors"
          >
            View All Categories
          </Link>
        </div>
      </div>
    </section>
  );
}
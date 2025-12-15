/**
 * Featured products section.
 */

"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Star, ShoppingCart } from "lucide-react";
import { apiClient, API_ENDPOINTS } from "@/lib/api";
import { Product } from "@/lib/types";

export function FeaturedProducts() {
  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchFeaturedProducts = async () => {
      try {
        setIsLoading(true);
        const response = await apiClient.get<Product[]>(API_ENDPOINTS.PRODUCTS.FEATURED);
        setProducts(response);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch products');
        // Fallback to mock data for demo
        setProducts([
          {
            id: '1',
            name: 'Premium Wireless Headphones',
            slug: 'premium-wireless-headphones',
            price: '299.99',
            compare_price: '399.99',
            is_on_sale: true,
            is_in_stock: true,
            short_description: 'High-quality wireless headphones with noise cancellation',
            category_name: 'Electronics',
            main_image: {
              id: '1',
              image: '/placeholder-product.jpg',
              alt_text: 'Premium Wireless Headphones',
              is_primary: true,
            }
          },
          {
            id: '2',
            name: 'Smart Fitness Watch',
            slug: 'smart-fitness-watch',
            price: '199.99',
            is_on_sale: false,
            is_in_stock: true,
            short_description: 'Track your fitness goals with this advanced smartwatch',
            category_name: 'Wearables',
            main_image: {
              id: '2',
              image: '/placeholder-product.jpg',
              alt_text: 'Smart Fitness Watch',
              is_primary: true,
            }
          },
          // Add more mock products as needed
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchFeaturedProducts();
  }, []);

  if (isLoading) {
    return (
      <section className="py-16">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold">Featured Products</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="aspect-square bg-gray-200 rounded-lg mb-4"></div>
                <div className="h-4 bg-gray-200 rounded mb-2"></div>
                <div className="h-4 bg-gray-200 rounded w-2/3"></div>
              </div>
            ))}
          </div>
        </div>
      </section>
    );
  }

  return (
    <section className="py-16">
      <div className="container mx-auto px-4">
        <div className="text-center mb-12">
          <h2 className="text-3xl font-bold mb-4">Featured Products</h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            Discover our hand-picked selection of premium products that our customers love most.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {products.map((product) => (
            <div key={product.id} className="group border rounded-lg overflow-hidden hover:shadow-lg transition-shadow">
              {/* Product Image */}
              <div className="aspect-square bg-gray-100 relative overflow-hidden">
                {product.main_image ? (
                  <div className="w-full h-full flex items-center justify-center text-6xl">
                    📱
                  </div>
                ) : (
                  <div className="w-full h-full flex items-center justify-center bg-gray-200">
                    <span className="text-gray-400">No Image</span>
                  </div>
                )}
                
                {product.is_on_sale && (
                  <div className="absolute top-2 left-2 bg-red-500 text-white px-2 py-1 text-xs rounded">
                    Sale
                  </div>
                )}

                {/* Add to Cart Overlay */}
                <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                  <button className="bg-white text-black px-4 py-2 rounded-lg flex items-center space-x-2 hover:bg-gray-100">
                    <ShoppingCart className="h-4 w-4" />
                    <span>Add to Cart</span>
                  </button>
                </div>
              </div>

              {/* Product Info */}
              <div className="p-4">
                <div className="text-sm text-muted-foreground mb-1">
                  {product.category_name}
                </div>
                
                <Link href={`/products/${product.slug}`}>
                  <h3 className="font-semibold mb-2 hover:text-primary line-clamp-2">
                    {product.name}
                  </h3>
                </Link>

                <p className="text-sm text-muted-foreground mb-3 line-clamp-2">
                  {product.short_description}
                </p>

                {/* Rating */}
                <div className="flex items-center space-x-1 mb-3">
                  {[...Array(5)].map((_, i) => (
                    <Star key={i} className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                  ))}
                  <span className="text-sm text-muted-foreground ml-1">(4.5)</span>
                </div>

                {/* Price */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <span className="font-bold text-lg">${product.price}</span>
                    {product.compare_price && (
                      <span className="text-sm text-muted-foreground line-through">
                        ${product.compare_price}
                      </span>
                    )}
                  </div>
                  
                  <div className={`text-xs px-2 py-1 rounded ${
                    product.is_in_stock 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {product.is_in_stock ? 'In Stock' : 'Out of Stock'}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="text-center mt-12">
          <Link 
            href="/products" 
            className="inline-flex items-center px-6 py-3 border border-primary text-primary rounded-lg hover:bg-primary hover:text-primary-foreground transition-colors"
          >
            View All Products
          </Link>
        </div>
      </div>
    </section>
  );
}
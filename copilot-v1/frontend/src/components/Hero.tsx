/**
 * Hero section for the homepage.
 */

import Link from "next/link";
import { ArrowRight } from "lucide-react";

export function Hero() {
  return (
    <section className="relative overflow-hidden bg-gradient-to-br from-primary/10 via-background to-secondary/10">
      <div className="container mx-auto px-4 py-24">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          {/* Content */}
          <div className="space-y-8">
            <div className="space-y-4">
              <h1 className="text-4xl md:text-6xl font-bold tracking-tight">
                Discover Amazing
                <span className="text-primary block">Products</span>
              </h1>
              <p className="text-xl text-muted-foreground max-w-md">
                Shop the latest trends and find exactly what you&apos;re looking for 
                in our curated collection of premium products.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row gap-4">
              <Link 
                href="/products"
                className="inline-flex items-center justify-center px-8 py-4 bg-primary text-primary-foreground rounded-lg font-semibold hover:bg-primary/90 transition-colors group"
              >
                Shop Now
                <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
              </Link>
              
              <Link 
                href="/categories"
                className="inline-flex items-center justify-center px-8 py-4 border border-border rounded-lg font-semibold hover:bg-accent hover:text-accent-foreground transition-colors"
              >
                Browse Categories
              </Link>
            </div>

            {/* Features */}
            <div className="grid grid-cols-3 gap-6 pt-8 border-t">
              <div className="text-center">
                <div className="text-2xl font-bold text-primary">10K+</div>
                <div className="text-sm text-muted-foreground">Products</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-primary">24/7</div>
                <div className="text-sm text-muted-foreground">Support</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-primary">Fast</div>
                <div className="text-sm text-muted-foreground">Shipping</div>
              </div>
            </div>
          </div>

          {/* Hero Image */}
          <div className="relative">
            <div className="aspect-square rounded-2xl bg-gradient-to-br from-primary/20 to-secondary/20 flex items-center justify-center">
              <div className="text-6xl opacity-20">🛍️</div>
            </div>
            {/* Floating cards */}
            <div className="absolute -top-4 -right-4 bg-background border rounded-lg p-4 shadow-lg">
              <div className="text-sm font-semibold">Free Shipping</div>
              <div className="text-xs text-muted-foreground">On orders over $100</div>
            </div>
            <div className="absolute -bottom-4 -left-4 bg-background border rounded-lg p-4 shadow-lg">
              <div className="text-sm font-semibold">30-Day Returns</div>
              <div className="text-xs text-muted-foreground">Hassle-free returns</div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
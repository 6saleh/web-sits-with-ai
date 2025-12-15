import { Hero } from "@/components/Hero";
import { FeaturedProducts } from "@/components/FeaturedProducts";
import { Categories } from "@/components/Categories";

export default function HomePage() {
  return (
    <div className="space-y-12">
      <Hero />
      <FeaturedProducts />
      <Categories />
    </div>
  );
}
import Navbar from "@/components/Navbar";
import Pricing from "@/components/Pricing";

export default function PricingPage() {
  return (
    <>
      <Navbar />
      <main className="max-w-5xl mx-auto px-6 pt-24 pb-16">
        <Pricing />
      </main>
    </>
  );
}

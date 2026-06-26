import Nav from "@/components/sections/Nav";
import Hero from "@/components/sections/Hero";
import PartsGrid from "@/components/sections/PartsGrid";
import FeaturedDemo from "@/components/sections/FeaturedDemo";
import Process from "@/components/sections/Process";
import SpecBand from "@/components/sections/SpecBand";
import Supercar from "@/components/sections/Supercar";
import Footer from "@/components/sections/Footer";

export default function Home() {
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <Nav />
      <main id="main" className="page">
        <Hero />
        <PartsGrid />
        <FeaturedDemo />
        <Process />
        <SpecBand />
        <Supercar />
      </main>
      <Footer />
    </>
  );
}

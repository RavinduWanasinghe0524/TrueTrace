import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Upload previews and diagnostic images already go directly to the browser.
  images: { unoptimized: true },
};

export default nextConfig;

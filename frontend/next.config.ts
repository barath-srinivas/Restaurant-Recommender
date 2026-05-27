import type { NextConfig } from "next";

/**
 * Proxy /api/* to the FastAPI backend (Railway).
 * Set NEXT_PUBLIC_API_URL in Vercel, then redeploy so rewrites are applied.
 */
const backendUrl = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "");

const nextConfig: NextConfig = {
  reactStrictMode: true,
  async rewrites() {
    if (!backendUrl) {
      return [];
    }
    return [
      {
        source: "/api/:path*",
        destination: `${backendUrl}/api/:path*`,
      },
    ];
  },
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "images.unsplash.com",
      },
    ],
  },
};

export default nextConfig;

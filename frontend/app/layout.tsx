import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Ask DK | Personal AI Assistant",

  description:
    "Explore Dayal Kumar Sarkar's professional experience, technical skills, projects and career opportunities through his personal AI assistant.",

  keywords: [
    "Dayal Kumar Sarkar",
    "Software Developer",
    "Frontend Developer",
    "Full Stack Developer",
    "Personal AI Assistant",
    "RAG",
    "Next.js",
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#171717] font-sans
      text-neutral-100 antialiased">
        {children}
      </body>
    </html>
  );
}
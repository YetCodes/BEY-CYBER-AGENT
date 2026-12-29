import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "BEY-ENTERPRISE-OS | Siber Güvenlik",
  description: "Otonom Siber Güvenlik Orkestratörü",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="tr">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}

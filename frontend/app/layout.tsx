import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Flowbench — Data Pipeline Visual Builder",
  description: "Drag-and-drop ETL workflow builder",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

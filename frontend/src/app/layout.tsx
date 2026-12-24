import type { Metadata } from "next";
import "./globals.css";
import { SidebarAudited as Sidebar } from "@/components/layout/sidebar-audited";
import { QueryProvider } from "@/components/providers/query-provider";

export const metadata: Metadata = {
  title: "RAG Engineering Lab",
  description: "Engineering dashboard for RAG architectures",
};
export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `(() => { const saved = localStorage.getItem("rag-lab-theme"); const light = saved ? saved === "light" : window.matchMedia("(prefers-color-scheme: light)").matches; if (light) document.documentElement.classList.add("light"); })()`,
          }}
        />
      </head>
      <body className="h-screen overflow-hidden">
        <QueryProvider>
          <div className="flex h-screen overflow-hidden">
            <Sidebar />
            <main className="ml-[330px] h-screen min-w-0 flex-1 overflow-y-auto">
              {children}
            </main>
          </div>
        </QueryProvider>
      </body>
    </html>
  );
}

import { NavLink, Outlet } from "react-router-dom";

import { cn } from "../../lib/utils";
import unionBankLogo from "../../../union_bank_logo.png";

const navItems = [
  { label: "Dashboard", to: "/" },
  { label: "Transactions", to: "/transactions" },
  { label: "Reports", to: "/reports" },
  { label: "Assistant", to: "/assistant" },
];

export const AppShell = () => {
  return (
    <div className="min-h-screen w-full bg-background text-text">
      <div className="flex min-h-screen w-full">
        <aside className="sticky top-0 hidden h-screen w-72 flex-col border-r border-border bg-panel p-5 shadow-soft lg:flex">
          <div className="mb-8 rounded-2xl bg-gradient-to-r from-primary/15 to-accent/15 p-3.5">
            <img
              src={unionBankLogo}
              alt="Union Bank logo"
              className="h-auto w-full object-contain"
            />
          </div>

          <nav className="space-y-1">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  cn(
                    "block rounded-lg px-3 py-2.5 text-base font-medium transition",
                    isActive
                      ? "bg-primary text-white shadow-soft"
                      : "text-slate-700 hover:bg-slate-100 hover:text-slate-900",
                  )
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="mt-auto" />
        </aside>

        <div className="flex min-h-screen flex-1 flex-col bg-panel">
          <header className="sticky top-0 z-10 border-b border-border bg-panel/95 px-5 py-5 backdrop-blur lg:px-8 lg:py-6">
            <div className="flex w-full items-center justify-between gap-5 rounded-2xl border border-border/80 bg-gradient-to-r from-surface to-panel px-5 py-3 shadow-soft lg:gap-6 lg:px-7 lg:py-4">
              <img
                src={unionBankLogo}
                alt="Union Bank logo"
                className="h-auto w-[16rem] object-contain lg:w-[22rem]"
              />
              <div className="mr-auto leading-tight">
                <h1 className="font-heading text-3xl font-extrabold tracking-tight lg:text-4xl">
                  Fraud Intelligence Hub
                </h1>
                <p className="mt-1.5 text-lg text-muted">AI-powered fraud operations and anomaly monitoring</p>
              </div>
            </div>
          </header>

          <main className="flex-1 p-5 lg:p-8">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  );
};

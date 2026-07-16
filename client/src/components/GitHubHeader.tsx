import { useState } from "react";
import { useLocation } from "wouter";
import { Menu, X, Search, Bell, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function GitHubHeader() {
  const [, setLocation] = useLocation();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { label: "Dashboard", href: "/dashboard" },
    { label: "Repositories", href: "/repositories" },
    { label: "Issues", href: "/issues" },
    { label: "Pull Requests", href: "/pull-requests" },
    { label: "Sync Status", href: "/sync-status" },
  ];

  return (
    <header className="sticky top-0 z-50 bg-[#0d1117] border-b border-[#30363d]">
      <div className="flex items-center justify-between h-16 px-4 md:px-6">
        {/* Logo */}
        <div className="flex items-center gap-8">
          <button
            onClick={() => setLocation("/")}
            className="flex items-center gap-2 hover:opacity-80 transition-opacity"
          >
            <div className="w-8 h-8 bg-gradient-to-br from-[#1f6feb] to-[#388bfd] rounded flex items-center justify-center">
              <span className="text-white font-bold text-sm">G</span>
            </div>
            <span className="text-[#c9d1d9] font-semibold hidden sm:inline">GitHub Backup</span>
          </button>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center gap-1">
            {navItems.map((item) => (
              <button
                key={item.href}
                onClick={() => setLocation(item.href)}
                className="px-3 py-2 text-sm text-[#8b949e] hover:text-[#c9d1d9] hover:bg-[#21262d] rounded transition-colors"
              >
                {item.label}
              </button>
            ))}
          </nav>
        </div>

        {/* Right Side Actions */}
        <div className="flex items-center gap-2">
          {/* Search - Desktop Only */}
          <div className="hidden lg:flex items-center bg-[#21262d] border border-[#30363d] rounded px-3 py-2 gap-2">
            <Search size={16} className="text-[#8b949e]" />
            <input
              type="text"
              placeholder="Search..."
              className="bg-transparent text-[#c9d1d9] placeholder-[#8b949e] outline-none text-sm w-32"
            />
          </div>

          {/* Notifications */}
          <Button
            variant="ghost"
            size="sm"
            className="text-[#8b949e] hover:text-[#c9d1d9] hover:bg-[#21262d]"
          >
            <Bell size={18} />
          </Button>

          {/* Logout */}
          <Button
            variant="ghost"
            size="sm"
            className="text-[#8b949e] hover:text-[#c9d1d9] hover:bg-[#21262d]"
          >
            <LogOut size={18} />
          </Button>

          {/* Mobile Menu Toggle */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden text-[#8b949e] hover:text-[#c9d1d9] p-2"
          >
            {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation */}
      {mobileMenuOpen && (
        <nav className="md:hidden border-t border-[#30363d] bg-[#161b22]">
          {navItems.map((item) => (
            <button
              key={item.href}
              onClick={() => {
                setLocation(item.href);
                setMobileMenuOpen(false);
              }}
              className="block w-full text-left px-4 py-3 text-sm text-[#8b949e] hover:text-[#c9d1d9] hover:bg-[#21262d] border-b border-[#30363d] transition-colors"
            >
              {item.label}
            </button>
          ))}
        </nav>
      )}
    </header>
  );
}

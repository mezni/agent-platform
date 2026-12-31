import {
  Activity,
  Bot,
  Boxes,
  CircleHelp,
  ClipboardCheck,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Users,
} from "lucide-react";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Agents", icon: Bot },
  { label: "Executions", icon: Activity },
  { label: "Approvals", icon: ClipboardCheck },
  { label: "Teams", icon: Users },
  { label: "Governance", icon: ShieldCheck },
];

function App() {
  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark"><Boxes size={21} /></div>
          <div>
            <div className="brand-name">Agent Platform</div>
            <div className="brand-caption">ENTERPRISE WORKSPACE</div>
          </div>
        </div>

        <div className="workspace-switcher">
          <div className="workspace-avatar">AC</div>
          <div className="workspace-copy">
            <strong>Acme Corporation</strong>
            <span>Default workspace</span>
          </div>
          <span className="switcher-chevron">⌄</span>
        </div>

        <div className="nav-section-label">WORKSPACE</div>
        <nav className="navigation" aria-label="Main navigation">
          {navigation.map(({ label, icon: Icon }, index) => (
            <a
              className={`nav-item ${index === 0 ? "active" : ""}`}
              href="#"
              key={label}
              aria-current={index === 0 ? "page" : undefined}
            >
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
            </a>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <a className="nav-item" href="#">
            <Settings size={18} strokeWidth={1.8} />
            <span>Settings</span>
          </a>
          <a className="nav-item" href="#">
            <CircleHelp size={18} strokeWidth={1.8} />
            <span>Help & support</span>
          </a>
          <div className="user-profile">
            <div className="user-avatar">MA</div>
            <div className="user-copy">
              <strong>Workspace Admin</strong>
              <span>Administrator</span>
            </div>
            <span className="profile-menu">···</span>
          </div>
        </div>
      </aside>

      <main className="main-panel">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> Overview</div>
          <div className="topbar-right">
            <span className="environment"><i /> Development</span>
            <div className="topbar-avatar">MA</div>
          </div>
        </header>
        <section className="content" aria-label="Workspace content">
          {/* Intentionally empty: product features will be added incrementally. */}
        </section>
      </main>
    </div>
  );
}

export default App;

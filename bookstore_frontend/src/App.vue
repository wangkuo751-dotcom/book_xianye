<script>
export default {
  onLaunch() {
    console.log("闲页 SPACE frontend started");
  }
};
</script>

<style>
page {
  min-height: 100%;
  --page-bg: #fff8ec;
  --panel-bg: rgba(255, 253, 246, 0.9);
  --panel-border: #ead8bd;
  --ink: #2b2119;
  --muted-ink: #7c6857;
  --brand: #9a5a27;
  --brand-dark: #75411f;
  --button-bg: #ffffff;
  --button-border: #d1d5db;
  --button-ink: #374151;
  --button-shadow: none;
  --font-small: 13px;
  --font-body: 15px;
  --font-title: 22px;
  --font-hero: 38px;
  --page-max: 1180px;
  background:
    radial-gradient(circle at 12% 8%, rgba(255, 255, 255, 0.96) 0 18%, rgba(255, 247, 229, 0.35) 28%, transparent 46%),
    linear-gradient(135deg, #fff8ec 0%, #f8eedf 48%, #f6ead7 100%);
  color: var(--ink);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: var(--font-body);
  line-height: 1.65;
  letter-spacing: 0;
}

button,
uni-button {
  box-sizing: border-box;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 32px;
  border: 1px solid var(--button-border);
  border-radius: 6px !important;
  background: var(--button-bg);
  color: var(--button-ink) !important;
  font-weight: 500;
  font-size: 14px;
  box-shadow: var(--button-shadow);
  line-height: 32px;
  padding: 0 12px !important;
  vertical-align: middle;
}

button[size="mini"],
uni-button[size="mini"] {
  min-height: 28px;
  height: 28px;
  line-height: 28px;
  padding: 0 10px !important;
  font-size: 13px;
}

button::after,
uni-button::after {
  border: 0;
}

button[disabled],
uni-button[disabled] {
  opacity: 0.58;
}

.page {
  width: min(100%, var(--page-max));
  margin: 0 auto;
  padding: 22px 18px 34px;
  min-height: 100vh;
  box-sizing: border-box;
}

.panel {
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: 8px;
  padding: 18px;
  box-shadow: 0 14px 36px rgba(129, 83, 40, 0.08);
  backdrop-filter: blur(10px);
}

.title {
  font-size: var(--font-title);
  font-weight: 800;
  line-height: 1.35;
  margin-bottom: 14px;
}

.muted {
  color: var(--muted-ink);
  font-size: var(--font-small);
  line-height: 1.55;
}

.row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.space-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.input {
  height: 40px;
  border: 1px solid #dec7a8;
  border-radius: 6px;
  padding: 0 10px;
  background: rgba(255, 252, 245, 0.92);
  color: var(--ink);
  font-size: 14px;
  box-sizing: border-box;
}

.primary-btn {
  background: #2563eb;
  color: #ffffff !important;
  border: 1px solid #2563eb;
  box-shadow: none;
}

.ghost-btn,
.text-btn {
  background: #ffffff;
  border: 1px solid #d1d5db;
  color: #374151 !important;
  box-shadow: none;
}

.danger-btn {
  background: #dc2626;
  color: #ffffff !important;
  border-color: #dc2626;
}
</style>

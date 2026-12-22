import { createFileRoute } from "@tanstack/react-router";

const TITLE = "Interactive Explainer — knowledge library";
const DESCRIPTION =
  "One shared player and every compiled domain: browse by category, search, and step through finance, law, history, biology, software and more.";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: TITLE },
      { name: "description", content: DESCRIPTION },
      { property: "og:title", content: TITLE },
      { property: "og:description", content: DESCRIPTION },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary" },
    ],
  }),
  component: Index,
});

// The library is the skill's own build output (public/library, written by scripts/build_workspace.py).
// It is shown as-is so the preview is exactly what a user gets in ~/explainer.
function Index() {
  return (
    <iframe
      src="/library/player.html"
      title="Knowledge library"
      className="block h-dvh w-full border-0"
    />
  );
}

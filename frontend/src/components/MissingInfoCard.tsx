import type { MissingInfoItem } from "../types";

export default function MissingInfoCard({ item }: { item: MissingInfoItem }) {
  return (
    <div className="card p-4 border-yellow-200">
      <p className="text-sm">
        <span className="text-yellow-700">⚠ {item.category?.replace(/_/g, " ") || "Missing information"}</span>
      </p>
      <p className="text-sm text-gray-700 mt-1">{item.description}</p>
    </div>
  );
}

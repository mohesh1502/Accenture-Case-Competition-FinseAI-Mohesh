import { useAuthStore } from '../../store/authStore'

const ROLE_LABELS: Record<string, string> = {
  executive: 'Executive',
  analyst: 'Analyst',
  regional_manager: 'Regional Manager',
  admin: 'Admin',
}

export default function RoleIndicator() {
  const user = useAuthStore((s) => s.user)
  if (!user) return null
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className="bg-[#a100ff]/15 px-2 py-0.5 text-xs font-medium text-[#a100ff]">
        {ROLE_LABELS[user.role] ?? user.role}
      </span>
      {user.region && <span className="text-[#666]">{user.region} Region</span>}
    </div>
  )
}

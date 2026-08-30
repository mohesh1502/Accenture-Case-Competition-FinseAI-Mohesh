export default function LoadingSpinner({ className = '' }: { className?: string }) {
  return (
    <div className={`flex items-center justify-center ${className}`}>
      <div className="h-6 w-6 animate-spin border-2 border-[#333] border-t-[#a100ff]" />
    </div>
  )
}

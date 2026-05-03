'use client'

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
}

export default function Card({ children, className = '', title }: CardProps) {
  return (
    <div className={`border-2 border-black p-6 ${className}`}>
      {title && (
        <h3 className="text-xl font-bold mb-4 pb-4 border-b border-black">
          {title}
        </h3>
      )}
      {children}
    </div>
  );
}

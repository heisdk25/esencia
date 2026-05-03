'use client'

interface TextareaProps {
  label?: string;
  placeholder?: string;
  value: string;
  onChange: (value: string) => void;
  rows?: number;
  disabled?: boolean;
  readOnly?: boolean;
  error?: string;
  className?: string;
}

export default function Textarea({
  label,
  placeholder,
  value,
  onChange,
  rows = 4,
  disabled = false,
  readOnly = false,
  error,
  className = '',
}: TextareaProps) {
  return (
    <div className={`w-full ${className}`}>
      {label && (
        <label className="block text-sm font-medium mb-2">
          {label}
        </label>
      )}
      <textarea
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        rows={rows}
        disabled={disabled}
        readOnly={readOnly}
        className={`w-full px-4 py-3 border-2 border-black bg-white text-black placeholder:text-muted focus:outline-none focus:border-muted resize-none ${
          error ? 'border-red-600' : ''
        } ${disabled || readOnly ? 'opacity-50 cursor-not-allowed' : ''}`}
      />
      {error && (
        <p className="mt-1 text-sm text-red-600">{error}</p>
      )}
    </div>
  );
}

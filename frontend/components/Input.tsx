'use client'

interface BaseInputProps {
  label?: string;
  placeholder?: string;
  disabled?: boolean;
  error?: string;
  className?: string;
  id?: string;
}

interface TextInputProps extends BaseInputProps {
  type?: 'text' | 'email' | 'password' | 'number';
  value: string;
  onChange: (value: string) => void;
}

interface FileInputProps extends BaseInputProps {
  type: 'file';
  onChange: (files: FileList | null) => void;
  accept?: string;
  multiple?: boolean;
}

type InputProps = TextInputProps | FileInputProps;

export default function Input(props: InputProps) {
  const { label, disabled = false, error, className = '', id } = props;

  if (props.type === 'file') {
    const { onChange, accept, multiple = false } = props;
    return (
      <div className={`w-full ${className}`}>
        {label && (
          <label className="block text-sm font-medium mb-2">
            {label}
          </label>
        )}
        <input
          type="file"
          onChange={(e) => onChange(e.target.files)}
          disabled={disabled}
          id={id}
          accept={accept}
          multiple={multiple}
          className={`w-full px-4 py-3 border-2 border-black bg-white text-black placeholder:text-muted focus:outline-none focus:border-muted ${
            error ? 'border-red-600' : ''
          } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
        />
        {error && (
          <p className="mt-1 text-sm text-red-600">{error}</p>
        )}
      </div>
    );
  }

  const { type = 'text', placeholder, value, onChange } = props;
  return (
    <div className={`w-full ${className}`}>
      {label && (
        <label className="block text-sm font-medium mb-2">
          {label}
        </label>
      )}
      <input
        type={type}
        placeholder={placeholder}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        id={id}
        className={`w-full px-4 py-3 border-2 border-black bg-white text-black placeholder:text-muted focus:outline-none focus:border-muted ${
          error ? 'border-red-600' : ''
        } ${disabled ? 'opacity-50 cursor-not-allowed' : ''}`}
      />
      {error && (
        <p className="mt-1 text-sm text-red-600">{error}</p>
      )}
    </div>
  );
}

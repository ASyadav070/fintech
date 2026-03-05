/** Component: Select */
export default function Select({ options, ...props }) {
    return (
        <select {...props} className="border rounded px-3 py-2">
            {options?.map(opt => <option key={opt.value} value={opt.value}>{opt.label}</option>)}
        </select>
    );
}

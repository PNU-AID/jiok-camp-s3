interface Column {
  key: string
  label: string
}

interface TableProps {
  columns: Column[]
  data: any[]
  onRowClick?: (row: any) => void
}

export default function Table({ columns, data, onRowClick }: TableProps) {
  return (
    <table className="table">
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col.key}>{col.label}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data.map((row, idx) => (
          <tr
            key={idx}
            onClick={() => onRowClick?.(row)}
            className={onRowClick ? 'clickable' : ''}
          >
            {columns.map((col) => (
              <td key={col.key}>
                {row[col.key] !== undefined && row[col.key] !== null
                  ? String(row[col.key])
                  : '-'}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  )
}


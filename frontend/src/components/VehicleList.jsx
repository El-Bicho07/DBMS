import React, {useState} from 'react'

const sampleVehicles = [
  { registration: '1234', make: 'Toyota', model: 'Corolla', year: 2015, mileage: 52000, status: 'Active' },
  { registration: '5678', make: 'Honda', model: 'City', year: 2018, mileage: 32000, status: 'Inactive' },
]

export default function VehicleList(){
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('')

  const filtered = sampleVehicles.filter(v => {
    return (!q || v.registration.includes(q) || v.make.toLowerCase().includes(q.toLowerCase()))
      && (!status || v.status === status)
  })

  return (
    <div className="min-h-screen py-12 bg-gray-50">
      <div className="max-w-6xl mx-auto px-4">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-3xl font-semibold text-gray-800">Vehicles</h1>
          <button className="inline-flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition">Add Vehicle</button>
        </div>

        <div className="card rounded-2xl shadow-sm bg-white p-6 mb-6">
          <form className="flex flex-col md:flex-row gap-3">
            <input
              value={q}
              onChange={e=>setQ(e.target.value)}
              className="rounded-lg border border-gray-300 placeholder-gray-400 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Search"
            />

            <select value={status} onChange={e=>setStatus(e.target.value)} className="rounded-lg border border-gray-300 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option value="">All Status</option>
              <option value="Active">Active</option>
              <option value="Inactive">Inactive</option>
            </select>

            <button type="button" className="ml-auto bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition">Filter</button>
          </form>
        </div>

        <div className="overflow-hidden rounded-2xl shadow-sm bg-white">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-transparent">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Reg No</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Make</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Model</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Year</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Mileage</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Status</th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wide">Actions</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-100">
              {filtered.map((v)=> (
                <tr key={v.registration} className="hover:bg-gray-50 transition">
                  <td className="px-6 py-3 text-sm text-gray-800">{v.registration}</td>
                  <td className="px-6 py-3 text-sm text-gray-800">{v.make}</td>
                  <td className="px-6 py-3 text-sm text-gray-800">{v.model}</td>
                  <td className="px-6 py-3 text-sm text-gray-800">{v.year}</td>
                  <td className="px-6 py-3 text-sm text-gray-800">{v.mileage}</td>
                  <td className="px-6 py-3">
                    {v.status === 'Active' ? (
                      <span className="px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">Active</span>
                    ) : (
                      <span className="px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-600">Inactive</span>
                    )}
                  </td>
                  <td className="px-6 py-3 text-sm">
                    <button className="inline-flex items-center gap-2 text-blue-600 hover:bg-blue-50 px-2 py-1 rounded-md">✏️ Edit</button>
                    <button className="inline-flex items-center gap-2 text-red-600 hover:bg-red-50 px-2 py-1 rounded-md ml-2">🗑️ Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

import { useState } from 'react'
import JobCard, { type Job } from './JobCard'

function App() {
  const [word, setWord] = useState('Masterarbeit')
  const [city, setCity] = useState('Stuttgart')
  const [radius, setRadius] = useState('30')
  const [jobs, setJobs] = useState<Job[]>([])
  const [message, setMessage] = useState('')

  async function search() {
    setJobs([])
    setMessage('Searching...')
    const query = new URLSearchParams({ word, city, radius })
    const response = await fetch(`/jobs?${query}`)
    if (!response.ok) {
      setMessage('Search failed. Is the API running?')
      return
    }
    const found: Job[] = await response.json()
    setJobs(found)
    setMessage(`${found.length} jobs found`)
  }

  return (
    <main>
      <h1>Job Match Assistant</h1>
      <div className="search">
        <label>
          Job
          <input value={word} onChange={(e) => setWord(e.target.value)} />
        </label>
        <label>
          City
          <input value={city} onChange={(e) => setCity(e.target.value)} />
        </label>
        <label>
          Km
          <input value={radius} onChange={(e) => setRadius(e.target.value)} />
        </label>
        <button onClick={search}>Search</button>
      </div>
      <p>{message}</p>
      {jobs.map((job) => (
        <JobCard key={job.job_number} job={job} />
      ))}
    </main>
  )
}

export default App
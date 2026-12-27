import { useState } from 'react'

type Job = {
  job_number: string
  title: string
  company: string
  city: string
  published: string
}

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
        <article key={job.job_number}>
          <h2>{job.title}</h2>
          <p>{job.company}, {job.city}</p>
        </article>
      ))}
    </main>
  )
}

export default App
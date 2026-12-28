import { useState } from 'react'

export type Job = {
  job_number: string
  title: string
  company: string
  city: string
}

type Match = {
  score: number
  requirements: { name: string; proof: string[] }[]
}

function JobCard({ job }: { job: Job }) {
  const [match, setMatch] = useState<Match | null>(null)
  const [message, setMessage] = useState('')

  async function checkMatch() {
    setMatch(null)
    setMessage('Nova is checking...')
    const response = await fetch(`/jobs/${job.job_number}/match`, { method: 'POST' })
    if (!response.ok) {
      setMessage('Check failed. Look at the API terminal.')
      return
    }
    setMatch(await response.json())
    setMessage('')
  }

  return (
    <article>
      <h2>{job.title}</h2>
      <p>{job.company}, {job.city}</p>
      <button onClick={checkMatch}>Check my match</button>
      <p>{message}</p>
      {match && (
        <div>
          <p className="score">{match.score} % match</p>
          <ul>
            {match.requirements.map((item) => (
              <li key={item.name}>
                {item.proof.length > 0 ? '✅' : '❌'} {item.name}
                <small>{item.proof.join(' | ')}</small>
              </li>
            ))}
          </ul>
        </div>
      )}
    </article>
  )
}

export default JobCard
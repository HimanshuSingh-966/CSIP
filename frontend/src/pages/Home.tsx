import { Link } from 'react-router-dom'

const features = [
  {
    title: 'Crop Prediction',
    desc: 'ML-powered recommendations from soil NPK, pH, and climate data.',
  },
  {
    title: 'Fertilizer Advice',
    desc: 'Rule-based chemical and organic fertilizer recommendations.',
  },
  {
    title: 'Soil Health Score',
    desc: '0–100 health index with strengths, weaknesses, and actions.',
  },
  {
    title: 'Crop Rotation',
    desc: 'Smart rotation plans for nitrogen fixation and pest management.',
  },
]

export function Home() {
  return (
    <div className="space-y-12">
      <section className="text-center space-y-6 py-8">
        <h1 className="text-4xl font-bold tracking-tight text-emerald-900 dark:text-emerald-300 md:text-5xl">
          Grow Smarter with Data-Driven Insights
        </h1>
        <p className="mx-auto max-w-2xl text-lg text-stone-600 dark:text-stone-400">
          An AI-powered agricultural decision-support platform that helps farmers
          determine the best crops, fertilizers, and soil improvement strategies.
        </p>
        <Link
          to="/analyze"
          className="inline-block rounded-xl bg-emerald-700 px-8 py-3 text-lg font-medium text-white shadow-lg hover:bg-emerald-800 transition dark:bg-emerald-600"
        >
          Start Soil Analysis
        </Link>
      </section>

      <section className="grid gap-6 sm:grid-cols-2">
        {features.map((f) => (
          <div
            key={f.title}
            className="rounded-2xl border border-stone-200 bg-white p-6 shadow-sm dark:border-stone-800 dark:bg-stone-900"
          >
            <h3 className="text-lg font-semibold text-emerald-800 dark:text-emerald-400">
              {f.title}
            </h3>
            <p className="mt-2 text-stone-600 dark:text-stone-400">{f.desc}</p>
          </div>
        ))}
      </section>
    </div>
  )
}

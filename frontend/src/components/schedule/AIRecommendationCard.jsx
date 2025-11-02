import { Brain, Clock, Droplet, TrendingUp } from 'lucide-react'
import Card from '../common/Card'
import Button from '../common/Button'
import { formatDuration } from '../../utils/formatters'
import { cn } from '../../utils/cn'

const AIRecommendationCard = ({ recommendation, onAccept, onDismiss }) => {
  if (!recommendation) return null

  const { action, time, duration, reasoning, confidence } = recommendation

  const confidenceColors = {
    high: 'bg-primary/10 text-primary border-primary/20',
    medium: 'bg-warning/10 text-warning border-warning/20',
    low: 'bg-gray-100 text-gray-600 border-gray-300'
  }

  return (
    <Card className="bg-gradient-to-br from-primary/5 to-water/5 border-2 border-primary/20">
      <div className="flex items-start gap-3 mb-4">
        <div className="p-3 rounded-full bg-primary/10">
          <Brain className="h-6 w-6 text-primary" />
        </div>
        <div className="flex-1">
          <h3 className="text-body-xl font-bold text-gray-900 mb-1">
            AI Recommendation
          </h3>
          <div
            className={cn(
              'inline-flex items-center gap-1 px-3 py-1 rounded-full text-caption font-medium border',
              confidenceColors[confidence]
            )}
          >
            <TrendingUp className="h-3 w-3" />
            {confidence} confidence
          </div>
        </div>
      </div>

      {action === 'water' ? (
        <>
          <div className="mb-4">
            <div className="text-heading-lg font-bold text-gray-900 mb-2">
              💧 Water tonight at {time}
            </div>
            <p className="text-body text-gray-700 mb-3">{reasoning}</p>
            <div className="flex items-center gap-2 text-body text-gray-600">
              <Clock className="h-5 w-5" />
              <span>Recommended duration: {formatDuration(duration)}</span>
            </div>
          </div>

          <div className="flex gap-3">
            <Button variant="primary" size="lg" onClick={onAccept} className="flex-1">
              <Droplet className="h-5 w-5 mr-2" />
              Accept & Schedule
            </Button>
            <Button variant="ghost" size="lg" onClick={onDismiss}>
              Not Now
            </Button>
          </div>
        </>
      ) : (
        <>
          <div className="mb-4">
            <div className="text-heading-lg font-bold text-gray-900 mb-2">
              ✓ No watering needed
            </div>
            <p className="text-body text-gray-700">{reasoning}</p>
          </div>
        </>
      )}
    </Card>
  )
}

export default AIRecommendationCard

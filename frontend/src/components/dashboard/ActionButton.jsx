import { Droplet, Check } from 'lucide-react'
import Button from '../common/Button'

const ActionButton = ({ moisture, onClick, loading }) => {
  const isDry = moisture < 60

  if (isDry) {
    return (
      <Button
        variant="primary"
        size="xl"
        onClick={onClick}
        loading={loading}
        className="shadow-lg"
      >
        <Droplet className="h-6 w-6 mr-2" />
        WATER NOW
      </Button>
    )
  }

  return (
    <Button
      variant="ghost"
      size="xl"
      disabled={true}
      className="bg-gray-100 text-gray-500 cursor-not-allowed"
    >
      <Check className="h-6 w-6 mr-2" />
      ALL GOOD
    </Button>
  )
}

export default ActionButton

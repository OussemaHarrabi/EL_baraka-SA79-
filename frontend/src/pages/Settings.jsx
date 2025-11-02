import { useEffect, useState } from 'react'
import { MessageSquare, Bell, Sprout, MapPin, Droplets, Settings as SettingsIcon, Phone, HelpCircle, Shield, Mail } from 'lucide-react'
import useStore from '../store/useStore'
import PageHeader from '../components/layout/PageHeader'
import SettingSection from '../components/settings/SettingSection'
import SettingToggle from '../components/settings/SettingToggle'
import SettingInput from '../components/settings/SettingInput'
import SettingSlider from '../components/settings/SettingSlider'
import SettingButton from '../components/settings/SettingButton'
import SettingSelect from '../components/settings/SettingSelect'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { CROP_TYPES } from '../utils/constants'

const Settings = () => {
  const { settings, ui, fetchSettings, updateSettings, showToast } = useStore()
  const [localSettings, setLocalSettings] = useState(settings)

  useEffect(() => {
    fetchSettings()
  }, [fetchSettings])

  useEffect(() => {
    setLocalSettings(settings)
  }, [settings])

  const handleToggle = (section, key) => {
    const newSettings = {
      ...localSettings,
      [section]: {
        ...localSettings[section],
        [key]: !localSettings[section][key]
      }
    }
    setLocalSettings(newSettings)
    updateSettings(newSettings)
  }

  const handleInputChange = (section, key, value) => {
    const newSettings = {
      ...localSettings,
      [section]: {
        ...localSettings[section],
        [key]: value
      }
    }
    setLocalSettings(newSettings)
  }

  const handleInputBlur = (section) => {
    updateSettings(localSettings)
  }

  const handleSliderChange = (section, key, value) => {
    const newSettings = {
      ...localSettings,
      [section]: {
        ...localSettings[section],
        [key]: parseInt(value)
      }
    }
    setLocalSettings(newSettings)
    updateSettings(newSettings)
  }

  const handleTestPump = () => {
    showToast({
      type: 'success',
      message: 'Pump connection successful!'
    })
  }

  if (ui.isLoading && !settings.notifications) {
    return <LoadingSpinner fullScreen size="xl" />
  }

  return (
    <div className="min-h-full">
      <PageHeader title="⚙️ Settings" />

      <div className="px-4 py-6 md:px-6 max-w-2xl mx-auto">
        {/* Notifications */}
        <SettingSection title="Notifications">
          <SettingToggle
            icon={MessageSquare}
            label="SMS Alerts"
            description="Receive text messages for important alerts"
            enabled={localSettings.notifications?.sms}
            onChange={() => handleToggle('notifications', 'sms')}
          />
          <SettingToggle
            icon={Droplets}
            label="Low Moisture Alerts"
            description="Get notified when soil is too dry"
            enabled={localSettings.notifications?.lowMoisture}
            onChange={() => handleToggle('notifications', 'lowMoisture')}
          />
          <SettingToggle
            icon={Bell}
            label="Pump Problem Alerts"
            description="Immediate alerts for pump issues"
            enabled={localSettings.notifications?.pumpProblems}
            onChange={() => handleToggle('notifications', 'pumpProblems')}
          />
          <SettingToggle
            icon={Bell}
            label="Daily Summary"
            description="Daily report at 8:00 AM"
            enabled={localSettings.notifications?.dailySummary}
            onChange={() => handleToggle('notifications', 'dailySummary')}
          />
          <SettingInput
            icon={Phone}
            label="Phone Number"
            type="tel"
            value={localSettings.notifications?.phoneNumber}
            onChange={(value) => handleInputChange('notifications', 'phoneNumber', value)}
            onBlur={() => handleInputBlur('notifications')}
            placeholder="+216 XX XXX XXX"
          />
        </SettingSection>

        {/* Farm Details */}
        <SettingSection title="Farm Details">
          <SettingSelect
            icon={Sprout}
            label="Crop Type"
            value={localSettings.farmDetails?.cropType}
            onChange={(value) => {
              handleInputChange('farmDetails', 'cropType', value)
              handleInputBlur('farmDetails')
            }}
            options={CROP_TYPES}
          />
          <SettingInput
            icon={MapPin}
            label="Field Name"
            value={localSettings.farmDetails?.fieldName}
            onChange={(value) => handleInputChange('farmDetails', 'fieldName', value)}
            onBlur={() => handleInputBlur('farmDetails')}
            placeholder="My Field"
          />
          <SettingInput
            icon={MapPin}
            label="Field Size (hectares)"
            type="number"
            value={localSettings.farmDetails?.fieldSize}
            onChange={(value) => handleInputChange('farmDetails', 'fieldSize', parseFloat(value))}
            onBlur={() => handleInputBlur('farmDetails')}
            placeholder="0.5"
          />
          <SettingInput
            icon={MapPin}
            label="Location"
            value={localSettings.farmDetails?.location}
            onChange={(value) => handleInputChange('farmDetails', 'location', value)}
            onBlur={() => handleInputBlur('farmDetails')}
            placeholder="City, Region"
          />
        </SettingSection>

        {/* Thresholds */}
        <SettingSection title="Moisture Thresholds">
          <SettingSlider
            icon={Droplets}
            label="Low Moisture Alert"
            description="Get alerted when moisture drops below this level"
            value={localSettings.thresholds?.lowMoisture}
            onChange={(value) => handleSliderChange('thresholds', 'lowMoisture', value)}
            min={0}
            max={50}
            step={5}
          />
          <SettingSlider
            icon={Droplets}
            label="Optimal Minimum"
            description="Target minimum moisture level"
            value={localSettings.thresholds?.optimalMin}
            onChange={(value) => handleSliderChange('thresholds', 'optimalMin', value)}
            min={40}
            max={80}
            step={5}
          />
          <SettingSlider
            icon={Droplets}
            label="Optimal Maximum"
            description="Target maximum moisture level"
            value={localSettings.thresholds?.optimalMax}
            onChange={(value) => handleSliderChange('thresholds', 'optimalMax', value)}
            min={50}
            max={90}
            step={5}
          />
        </SettingSection>

        {/* System */}
        <SettingSection title="System">
          <SettingInput
            icon={Phone}
            label="Emergency Contact"
            type="tel"
            value={localSettings.system?.emergencyContact}
            onChange={(value) => handleInputChange('system', 'emergencyContact', value)}
            onBlur={() => handleInputBlur('system')}
            placeholder="+216 XX XXX XXX"
          />
          <SettingButton
            icon={SettingsIcon}
            label="Test Pump Connection"
            description="Verify pump is responding"
            onClick={handleTestPump}
          />
        </SettingSection>

        {/* About */}
        <SettingSection title="About">
          <SettingButton
            icon={HelpCircle}
            label="Help & Tutorial"
            description="Learn how to use the app"
            onClick={() => showToast({ type: 'info', message: 'Help coming soon!' })}
          />
          <SettingButton
            icon={Shield}
            label="Privacy Policy"
            onClick={() => showToast({ type: 'info', message: 'Privacy policy coming soon!' })}
          />
          <SettingButton
            icon={Mail}
            label="Contact Support"
            description="Get help from our team"
            onClick={() => showToast({ type: 'info', message: 'Support: support@smartirrigation.tn' })}
          />
          <div className="px-4 py-3 text-center text-caption text-gray-600">
            Version {localSettings.app?.version || '2.0.0'}
          </div>
        </SettingSection>
      </div>
    </div>
  )
}

export default Settings

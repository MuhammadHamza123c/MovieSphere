import { subscribePush } from '../api/endpoints'

const VAPID_PUBLIC_KEY = 'BA54yZO-Ba4663OHp4SwjWzo165mOg4iE2rJba6A61yB9IjvujLZNtIWQVIr5GHzq233XlRZmDrPlXuihpQt6Zk'

// Makes sure this browser can receive push notifications and is saved on the server.
export async function ensurePushSubscription() {
  if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) {
    throw new Error('Notifications are not supported in this browser.')
  }
  if (Notification.permission === 'denied') {
    throw new Error('Notifications are blocked. Allow them in your browser site settings.')
  }
  if (Notification.permission !== 'granted') {
    const permission = await Notification.requestPermission()
    if (permission !== 'granted') throw new Error('Please allow notifications to get reminders.')
  }

  const reg = await navigator.serviceWorker.register('/sw.js', { scope: '/' })
  await navigator.serviceWorker.ready

  let sub = await reg.pushManager.getSubscription()
  if (!sub) {
    sub = await reg.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: VAPID_PUBLIC_KEY,
    })
  }
  const json = sub.toJSON()
  await subscribePush({
    endpoint: json.endpoint,
    p256dh_key: json.keys.p256dh,
    auth_key: json.keys.auth,
  })
}

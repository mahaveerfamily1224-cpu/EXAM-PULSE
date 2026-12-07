import { registerPlugin, Capacitor } from '@capacitor/core';
import { PushNotifications } from '@capacitor/push-notifications';
import { FCM } from '@capacitor-community/fcm';
import './firebase-config.js';
import { applicationState } from './recruitment-dates.mjs';

const ExamPulseSync = registerPlugin('ExamPulseSync');
window.ExamPulseSync = ExamPulseSync;
window.ExamPulseApplicationState = applicationState;

if (Capacitor.isNativePlatform()) {
  ExamPulseSync.scheduleBackgroundSync().catch(error => console.warn('Background sync scheduling failed', error));

  if (window.EXAM_PULSE_FCM_ENABLED) {
    PushNotifications.addListener('registration', async () => {
      try {
        await FCM.subscribeTo({ topic: 'exam_pulse_all_users' });
        console.info('Subscribed to EXAM PULSE job alerts.');
      } catch (error) {
        console.warn('FCM topic subscription failed', error);
      }
    });
    PushNotifications.addListener('pushNotificationReceived', async () => {
      try { await ExamPulseSync.syncNow(); } catch {}
      window.dispatchEvent(new Event('examPulseSyncRequested'));
    });
    PushNotifications.addListener('pushNotificationActionPerformed', async () => {
      try { await ExamPulseSync.syncNow(); } catch {}
      window.dispatchEvent(new Event('examPulseSyncRequested'));
    });
    window.enableExamPulseNotifications = async () => {
      try {
        let permission = await PushNotifications.checkPermissions();
        if (permission.receive !== 'granted') permission = await PushNotifications.requestPermissions();
        if (permission.receive !== 'granted') {
          window.alert('Notifications are disabled. You can enable them in Android app settings.');
          return;
        }
        await PushNotifications.register();
        window.alert('EXAM PULSE job alerts enabled.');
      } catch (error) {
        console.error(error);
        window.alert('Could not enable notifications. Please check Firebase setup and try again.');
      }
    };
  }
}

try {
  await import('./app.js');
} catch (error) {
  console.error('EXAM PULSE startup failed:', error);
  const root = document.getElementById('view');
  if (root) {
    root.innerHTML = '<section class="panel" role="alert"><h1>EXAM PULSE could not start</h1><p>The app encountered a startup error. Please close and reopen the app. If this continues, send the support team this error code:</p><code>APP_STARTUP_ERROR</code></section>';
  }
}

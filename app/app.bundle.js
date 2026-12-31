var __create = Object.create;
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __getProtoOf = Object.getPrototypeOf;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __esm = (fn, res) => function __init() {
  return fn && (res = (0, fn[__getOwnPropNames(fn)[0]])(fn = 0)), res;
};
var __commonJS = (cb, mod) => function __require() {
  return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
};
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
  mod
));

// node_modules/@capacitor/core/dist/index.js
var ExceptionCode, CapacitorException, getPlatformId, createCapacitor, initCapacitorGlobal, Capacitor, registerPlugin, WebPlugin, encode, decode, CapacitorCookiesPluginWeb, CapacitorCookies, readBlobAsBase64, normalizeHttpHeaders, buildUrlParams, buildRequestInit, CapacitorHttpPluginWeb, CapacitorHttp;
var init_dist = __esm({
  "node_modules/@capacitor/core/dist/index.js"() {
    (function(ExceptionCode2) {
      ExceptionCode2["Unimplemented"] = "UNIMPLEMENTED";
      ExceptionCode2["Unavailable"] = "UNAVAILABLE";
    })(ExceptionCode || (ExceptionCode = {}));
    CapacitorException = class extends Error {
      constructor(message, code, data) {
        super(message);
        this.message = message;
        this.code = code;
        this.data = data;
      }
    };
    getPlatformId = (win) => {
      var _a, _b;
      if (win === null || win === void 0 ? void 0 : win.androidBridge) {
        return "android";
      } else if ((_b = (_a = win === null || win === void 0 ? void 0 : win.webkit) === null || _a === void 0 ? void 0 : _a.messageHandlers) === null || _b === void 0 ? void 0 : _b.bridge) {
        return "ios";
      } else {
        return "web";
      }
    };
    createCapacitor = (win) => {
      const capCustomPlatform = win.CapacitorCustomPlatform || null;
      const cap = win.Capacitor || {};
      const Plugins = cap.Plugins = cap.Plugins || {};
      const getPlatform = () => {
        return capCustomPlatform !== null ? capCustomPlatform.name : getPlatformId(win);
      };
      const isNativePlatform = () => getPlatform() !== "web";
      const isPluginAvailable = (pluginName) => {
        const plugin = registeredPlugins.get(pluginName);
        if (plugin === null || plugin === void 0 ? void 0 : plugin.platforms.has(getPlatform())) {
          return true;
        }
        if (getPluginHeader(pluginName)) {
          return true;
        }
        return false;
      };
      const getPluginHeader = (pluginName) => {
        var _a;
        return (_a = cap.PluginHeaders) === null || _a === void 0 ? void 0 : _a.find((h) => h.name === pluginName);
      };
      const handleError = (err) => win.console.error(err);
      const registeredPlugins = /* @__PURE__ */ new Map();
      const registerPlugin2 = (pluginName, jsImplementations = {}) => {
        const registeredPlugin = registeredPlugins.get(pluginName);
        if (registeredPlugin) {
          console.warn(`Capacitor plugin "${pluginName}" already registered. Cannot register plugins twice.`);
          return registeredPlugin.proxy;
        }
        const platform = getPlatform();
        const pluginHeader = getPluginHeader(pluginName);
        let jsImplementation;
        const loadPluginImplementation = async () => {
          if (!jsImplementation && platform in jsImplementations) {
            jsImplementation = typeof jsImplementations[platform] === "function" ? jsImplementation = await jsImplementations[platform]() : jsImplementation = jsImplementations[platform];
          } else if (capCustomPlatform !== null && !jsImplementation && "web" in jsImplementations) {
            jsImplementation = typeof jsImplementations["web"] === "function" ? jsImplementation = await jsImplementations["web"]() : jsImplementation = jsImplementations["web"];
          }
          return jsImplementation;
        };
        const createPluginMethod = (impl, prop) => {
          var _a, _b;
          if (pluginHeader) {
            const methodHeader = pluginHeader === null || pluginHeader === void 0 ? void 0 : pluginHeader.methods.find((m) => prop === m.name);
            if (methodHeader) {
              if (methodHeader.rtype === "promise") {
                return (options) => cap.nativePromise(pluginName, prop.toString(), options);
              } else {
                return (options, callback) => cap.nativeCallback(pluginName, prop.toString(), options, callback);
              }
            } else if (impl) {
              return (_a = impl[prop]) === null || _a === void 0 ? void 0 : _a.bind(impl);
            }
          } else if (impl) {
            return (_b = impl[prop]) === null || _b === void 0 ? void 0 : _b.bind(impl);
          } else {
            throw new CapacitorException(`"${pluginName}" plugin is not implemented on ${platform}`, ExceptionCode.Unimplemented);
          }
        };
        const createPluginMethodWrapper = (prop) => {
          let remove;
          const wrapper = (...args) => {
            const p = loadPluginImplementation().then((impl) => {
              const fn = createPluginMethod(impl, prop);
              if (fn) {
                const p2 = fn(...args);
                remove = p2 === null || p2 === void 0 ? void 0 : p2.remove;
                return p2;
              } else {
                throw new CapacitorException(`"${pluginName}.${prop}()" is not implemented on ${platform}`, ExceptionCode.Unimplemented);
              }
            });
            if (prop === "addListener") {
              p.remove = async () => remove();
            }
            return p;
          };
          wrapper.toString = () => `${prop.toString()}() { [capacitor code] }`;
          Object.defineProperty(wrapper, "name", {
            value: prop,
            writable: false,
            configurable: false
          });
          return wrapper;
        };
        const addListener = createPluginMethodWrapper("addListener");
        const removeListener = createPluginMethodWrapper("removeListener");
        const addListenerNative = (eventName, callback) => {
          const call = addListener({ eventName }, callback);
          const remove = async () => {
            const callbackId = await call;
            removeListener({
              eventName,
              callbackId
            }, callback);
          };
          const p = new Promise((resolve) => call.then(() => resolve({ remove })));
          p.remove = async () => {
            console.warn(`Using addListener() without 'await' is deprecated.`);
            await remove();
          };
          return p;
        };
        const proxy = new Proxy({}, {
          get(_, prop) {
            switch (prop) {
              // https://github.com/facebook/react/issues/20030
              case "$$typeof":
                return void 0;
              case "toJSON":
                return () => ({});
              case "addListener":
                return pluginHeader ? addListenerNative : addListener;
              case "removeListener":
                return removeListener;
              default:
                return createPluginMethodWrapper(prop);
            }
          }
        });
        Plugins[pluginName] = proxy;
        registeredPlugins.set(pluginName, {
          name: pluginName,
          proxy,
          platforms: /* @__PURE__ */ new Set([...Object.keys(jsImplementations), ...pluginHeader ? [platform] : []])
        });
        return proxy;
      };
      if (!cap.convertFileSrc) {
        cap.convertFileSrc = (filePath) => filePath;
      }
      cap.getPlatform = getPlatform;
      cap.handleError = handleError;
      cap.isNativePlatform = isNativePlatform;
      cap.isPluginAvailable = isPluginAvailable;
      cap.registerPlugin = registerPlugin2;
      cap.Exception = CapacitorException;
      cap.DEBUG = !!cap.DEBUG;
      cap.isLoggingEnabled = !!cap.isLoggingEnabled;
      return cap;
    };
    initCapacitorGlobal = (win) => win.Capacitor = createCapacitor(win);
    Capacitor = /* @__PURE__ */ initCapacitorGlobal(typeof globalThis !== "undefined" ? globalThis : typeof self !== "undefined" ? self : typeof window !== "undefined" ? window : typeof global !== "undefined" ? global : {});
    registerPlugin = Capacitor.registerPlugin;
    WebPlugin = class {
      constructor() {
        this.listeners = {};
        this.retainedEventArguments = {};
        this.windowListeners = {};
      }
      addListener(eventName, listenerFunc) {
        let firstListener = false;
        const listeners = this.listeners[eventName];
        if (!listeners) {
          this.listeners[eventName] = [];
          firstListener = true;
        }
        this.listeners[eventName].push(listenerFunc);
        const windowListener = this.windowListeners[eventName];
        if (windowListener && !windowListener.registered) {
          this.addWindowListener(windowListener);
        }
        if (firstListener) {
          this.sendRetainedArgumentsForEvent(eventName);
        }
        const remove = async () => this.removeListener(eventName, listenerFunc);
        const p = Promise.resolve({ remove });
        return p;
      }
      async removeAllListeners() {
        this.listeners = {};
        for (const listener in this.windowListeners) {
          this.removeWindowListener(this.windowListeners[listener]);
        }
        this.windowListeners = {};
      }
      notifyListeners(eventName, data, retainUntilConsumed) {
        const listeners = this.listeners[eventName];
        if (!listeners) {
          if (retainUntilConsumed) {
            let args = this.retainedEventArguments[eventName];
            if (!args) {
              args = [];
            }
            args.push(data);
            this.retainedEventArguments[eventName] = args;
          }
          return;
        }
        listeners.forEach((listener) => listener(data));
      }
      hasListeners(eventName) {
        var _a;
        return !!((_a = this.listeners[eventName]) === null || _a === void 0 ? void 0 : _a.length);
      }
      registerWindowListener(windowEventName, pluginEventName) {
        this.windowListeners[pluginEventName] = {
          registered: false,
          windowEventName,
          pluginEventName,
          handler: (event) => {
            this.notifyListeners(pluginEventName, event);
          }
        };
      }
      unimplemented(msg = "not implemented") {
        return new Capacitor.Exception(msg, ExceptionCode.Unimplemented);
      }
      unavailable(msg = "not available") {
        return new Capacitor.Exception(msg, ExceptionCode.Unavailable);
      }
      async removeListener(eventName, listenerFunc) {
        const listeners = this.listeners[eventName];
        if (!listeners) {
          return;
        }
        const index = listeners.indexOf(listenerFunc);
        this.listeners[eventName].splice(index, 1);
        if (!this.listeners[eventName].length) {
          this.removeWindowListener(this.windowListeners[eventName]);
        }
      }
      addWindowListener(handle) {
        window.addEventListener(handle.windowEventName, handle.handler);
        handle.registered = true;
      }
      removeWindowListener(handle) {
        if (!handle) {
          return;
        }
        window.removeEventListener(handle.windowEventName, handle.handler);
        handle.registered = false;
      }
      sendRetainedArgumentsForEvent(eventName) {
        const args = this.retainedEventArguments[eventName];
        if (!args) {
          return;
        }
        delete this.retainedEventArguments[eventName];
        args.forEach((arg) => {
          this.notifyListeners(eventName, arg);
        });
      }
    };
    encode = (str) => encodeURIComponent(str).replace(/%(2[346B]|5E|60|7C)/g, decodeURIComponent).replace(/[()]/g, escape);
    decode = (str) => str.replace(/(%[\dA-F]{2})+/gi, decodeURIComponent);
    CapacitorCookiesPluginWeb = class extends WebPlugin {
      async getCookies() {
        const cookies = document.cookie;
        const cookieMap = {};
        cookies.split(";").forEach((cookie) => {
          if (cookie.length <= 0)
            return;
          let [key, value] = cookie.replace(/=/, "CAP_COOKIE").split("CAP_COOKIE");
          key = decode(key).trim();
          value = decode(value).trim();
          cookieMap[key] = value;
        });
        return cookieMap;
      }
      async setCookie(options) {
        try {
          const encodedKey = encode(options.key);
          const encodedValue = encode(options.value);
          const expires = `; expires=${(options.expires || "").replace("expires=", "")}`;
          const path = (options.path || "/").replace("path=", "");
          const domain = options.url != null && options.url.length > 0 ? `domain=${options.url}` : "";
          document.cookie = `${encodedKey}=${encodedValue || ""}${expires}; path=${path}; ${domain};`;
        } catch (error) {
          return Promise.reject(error);
        }
      }
      async deleteCookie(options) {
        try {
          document.cookie = `${options.key}=; Max-Age=0`;
        } catch (error) {
          return Promise.reject(error);
        }
      }
      async clearCookies() {
        try {
          const cookies = document.cookie.split(";") || [];
          for (const cookie of cookies) {
            document.cookie = cookie.replace(/^ +/, "").replace(/=.*/, `=;expires=${(/* @__PURE__ */ new Date()).toUTCString()};path=/`);
          }
        } catch (error) {
          return Promise.reject(error);
        }
      }
      async clearAllCookies() {
        try {
          await this.clearCookies();
        } catch (error) {
          return Promise.reject(error);
        }
      }
    };
    CapacitorCookies = registerPlugin("CapacitorCookies", {
      web: () => new CapacitorCookiesPluginWeb()
    });
    readBlobAsBase64 = async (blob) => new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const base64String = reader.result;
        resolve(base64String.indexOf(",") >= 0 ? base64String.split(",")[1] : base64String);
      };
      reader.onerror = (error) => reject(error);
      reader.readAsDataURL(blob);
    });
    normalizeHttpHeaders = (headers = {}) => {
      const originalKeys = Object.keys(headers);
      const loweredKeys = Object.keys(headers).map((k) => k.toLocaleLowerCase());
      const normalized = loweredKeys.reduce((acc, key, index) => {
        acc[key] = headers[originalKeys[index]];
        return acc;
      }, {});
      return normalized;
    };
    buildUrlParams = (params, shouldEncode = true) => {
      if (!params)
        return null;
      const output = Object.entries(params).reduce((accumulator, entry) => {
        const [key, value] = entry;
        let encodedValue;
        let item;
        if (Array.isArray(value)) {
          item = "";
          value.forEach((str) => {
            encodedValue = shouldEncode ? encodeURIComponent(str) : str;
            item += `${key}=${encodedValue}&`;
          });
          item.slice(0, -1);
        } else {
          encodedValue = shouldEncode ? encodeURIComponent(value) : value;
          item = `${key}=${encodedValue}`;
        }
        return `${accumulator}&${item}`;
      }, "");
      return output.substr(1);
    };
    buildRequestInit = (options, extra = {}) => {
      const output = Object.assign({ method: options.method || "GET", headers: options.headers }, extra);
      const headers = normalizeHttpHeaders(options.headers);
      const type = headers["content-type"] || "";
      if (typeof options.data === "string") {
        output.body = options.data;
      } else if (type.includes("application/x-www-form-urlencoded")) {
        const params = new URLSearchParams();
        for (const [key, value] of Object.entries(options.data || {})) {
          params.set(key, value);
        }
        output.body = params.toString();
      } else if (type.includes("multipart/form-data") || options.data instanceof FormData) {
        const form = new FormData();
        if (options.data instanceof FormData) {
          options.data.forEach((value, key) => {
            form.append(key, value);
          });
        } else {
          for (const key of Object.keys(options.data)) {
            form.append(key, options.data[key]);
          }
        }
        output.body = form;
        const headers2 = new Headers(output.headers);
        headers2.delete("content-type");
        output.headers = headers2;
      } else if (type.includes("application/json") || typeof options.data === "object") {
        output.body = JSON.stringify(options.data);
      }
      return output;
    };
    CapacitorHttpPluginWeb = class extends WebPlugin {
      /**
       * Perform an Http request given a set of options
       * @param options Options to build the HTTP request
       */
      async request(options) {
        const requestInit = buildRequestInit(options, options.webFetchExtra);
        const urlParams = buildUrlParams(options.params, options.shouldEncodeUrlParams);
        const url = urlParams ? `${options.url}?${urlParams}` : options.url;
        const response = await fetch(url, requestInit);
        const contentType = response.headers.get("content-type") || "";
        let { responseType = "text" } = response.ok ? options : {};
        if (contentType.includes("application/json")) {
          responseType = "json";
        }
        let data;
        let blob;
        switch (responseType) {
          case "arraybuffer":
          case "blob":
            blob = await response.blob();
            data = await readBlobAsBase64(blob);
            break;
          case "json":
            data = await response.json();
            break;
          case "document":
          case "text":
          default:
            data = await response.text();
        }
        const headers = {};
        response.headers.forEach((value, key) => {
          headers[key] = value;
        });
        return {
          data,
          headers,
          status: response.status,
          url: response.url
        };
      }
      /**
       * Perform an Http GET request given a set of options
       * @param options Options to build the HTTP request
       */
      async get(options) {
        return this.request(Object.assign(Object.assign({}, options), { method: "GET" }));
      }
      /**
       * Perform an Http POST request given a set of options
       * @param options Options to build the HTTP request
       */
      async post(options) {
        return this.request(Object.assign(Object.assign({}, options), { method: "POST" }));
      }
      /**
       * Perform an Http PUT request given a set of options
       * @param options Options to build the HTTP request
       */
      async put(options) {
        return this.request(Object.assign(Object.assign({}, options), { method: "PUT" }));
      }
      /**
       * Perform an Http PATCH request given a set of options
       * @param options Options to build the HTTP request
       */
      async patch(options) {
        return this.request(Object.assign(Object.assign({}, options), { method: "PATCH" }));
      }
      /**
       * Perform an Http DELETE request given a set of options
       * @param options Options to build the HTTP request
       */
      async delete(options) {
        return this.request(Object.assign(Object.assign({}, options), { method: "DELETE" }));
      }
    };
    CapacitorHttp = registerPlugin("CapacitorHttp", {
      web: () => new CapacitorHttpPluginWeb()
    });
  }
});

// node_modules/@capacitor-community/fcm/dist/esm/web.js
var web_exports = {};
__export(web_exports, {
  FCM: () => FCM,
  FCMWeb: () => FCMWeb
});
var FCMWeb, FCM;
var init_web = __esm({
  "node_modules/@capacitor-community/fcm/dist/esm/web.js"() {
    init_dist();
    FCMWeb = class extends WebPlugin {
      constructor() {
        super();
      }
      subscribeTo(_options) {
        throw this.unimplemented("Not implemented on web.");
      }
      unsubscribeFrom(_options) {
        throw this.unimplemented("Not implemented on web.");
      }
      getToken() {
        throw this.unimplemented("Not implemented on web.");
      }
      deleteInstance() {
        throw this.unimplemented("Not implemented on web.");
      }
      setAutoInit(_options) {
        throw this.unimplemented("Not implemented on web.");
      }
      isAutoInitEnabled() {
        throw this.unimplemented("Not implemented on web.");
      }
      refreshToken() {
        throw this.unimplemented("Not implemented on web.");
      }
    };
    FCM = new FCMWeb();
  }
});

// app/src/app.js
var require_app = __commonJS({
  "app/src/app.js"() {
    if (window.Capacitor && typeof window.Capacitor.isNativePlatform === "function" && window.Capacitor.isNativePlatform()) document.documentElement.classList.add("native-app");
    var STORAGE_KEY = "exam-pulse-v1";
    var state = { page: "home", lang: "en", theme: "system", jobs: [], events: [], categories: [], sources: [], sourceChecks: [], results: [], saved: [], tracker: {}, profile: null, selectedJob: null, query: "", filters: { region: "", category: "", qualification: "", status: "open" }, dataMeta: { lastCheck: null, source: "not-loaded", loading: true, error: null } };
    var stages = ["Interested", "To Apply", "Applied", "Admit Card", "Exam Completed", "Result Awaited"];
    var dict = {
      en: { home: "Home", explore: "Explore jobs", results: "Results", closed: "Closed vacancies", closedSub: "Application deadline has passed. These vacancies remain available for reference.", eligibility: "Eligibility", calendar: "Exam calendar", saved: "Saved jobs", tracker: "Application tracker", notifications: "Reminders", profile: "Profile & settings", menu: "MENU", welcome: "Find your next opportunity", sub: "Government recruitment information, with official sources at the centre.", open: "Open applications", closing: "Closing soon", savedCount: "Saved jobs", upcoming: "Upcoming dates", latest: "Recruitment opportunities", browse: "Browse categories", search: "Search post, department or notification number", region: "Region", category: "Category", qualification: "Qualification", all: "All", central: "All India", tn: "Tamil Nadu", status: "Application status", openOnly: "Open only", allStatuses: "All statuses", applyBy: "Apply by", vacancies: "Vacancies", source: "Official source", lastChecked: "Last checked", save: "Save job", unsave: "Remove saved", details: "View details", noJobs: "No published vacancies yet", noJobsSub: "Listings are collected from public and third-party sources. Verify every detail on the recruiting authority\u2019s official website.", demoWarning: "No live recruitment records are currently published. Please check official portals directly.", verified: "Verified", review: "Review required", notVerified: "Not verified", jobDetails: "Recruitment details", notification: "Official notification", apply: "Official application", overview: "Overview", eligibilityTitle: "Your eligibility profile", eligibilitySub: "Enter your details. Results are preliminary and depend on the rules recorded from each official notification.", dob: "Date of birth", degree: "Qualification", discipline: "Discipline / degree", categoryLabel: "Category", preferredRegion: "Preferred region", saveProfile: "Save profile", evaluate: "Check against published jobs", match: "Eligibility result", potential: "Potentially eligible", notEligible: "Not eligible", reviewRequired: "Review required", reason: "Reason", noProfile: "Add your eligibility profile to check matching jobs.", profileSaved: "Profile saved on this device.", events: "Exam and recruitment dates", noEvents: "No verified calendar events yet.", trackerSub: "Follow each opportunity from interest to result.", stage: "Application stage", change: "Update stage", addTracker: "Track this job", emptySaved: "No saved jobs", emptyTracker: "No tracked applications", emptySub: "Save or track a published opportunity to see it here.", reminders: "Local reminders", reminderSub: "Set a reminder for a saved job deadline. Reminders are stored on this device.", setReminder: "Remind me", reminderSet: "Reminder saved locally", noReminders: "No local reminders set.", language: "Language", theme: "Theme", light: "Light", dark: "Dark", system: "System default", export: "Export my data", import: "Import backup", dataPrivacy: "Your profile, saved jobs and tracker remain on this device.", offline: "Offline data", lastSync: "Last data update", noUpdate: "Not recorded", officialNote: "EXAM PULSE is an independent information app, not a government department or recruiting authority. Listings are not authenticated by EXAM PULSE. Verify vacancy details, eligibility, dates and application links directly on the recruiting authority\u2019s official website. Do not rely on this app blindly.", back: "Back", allIndia: "All India", state: "State", salary: "Salary", age: "Age limit", fees: "Application fee", selection: "Selection process", dates: "Important dates", qualificationReq: "Educational qualification", eligibilityReq: "Eligibility", noInfo: "Not stated in structured data \u2014 read the official notice.", searchEmpty: "No matching jobs. Try changing your filters.", newReminder: "Choose a deadline reminder", daysBefore: "Days before deadline", oneDay: "1 day", threeDays: "3 days", sevenDays: "7 days", reminderPermission: "Browser notifications are optional. This app cannot guarantee background alerts.", unknown: "Not available", profileName: "Candidate profile", statusPublished: "Published", disclaimer: "Preliminary matching only. Final eligibility is decided by the recruiting authority." },
      ta: { home: "\u0BAE\u0BC1\u0B95\u0BAA\u0BCD\u0BAA\u0BC1", explore: "\u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0B9F\u0BC1", results: "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD", closed: "\u0BAE\u0BC1\u0B9F\u0BBF\u0BA8\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD", closedSub: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B95\u0BCD \u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA4\u0BC7\u0BA4\u0BBF \u0BAE\u0BC1\u0B9F\u0BBF\u0BA8\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD. \u0B95\u0BC1\u0BB1\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BCD\u0B95\u0BBE\u0B95 \u0B87\u0B99\u0BCD\u0B95\u0BC7 \u0B87\u0BB0\u0BC1\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD.", eligibility: "\u0BA4\u0B95\u0BC1\u0BA4\u0BBF", calendar: "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0B85\u0B9F\u0BCD\u0B9F\u0BB5\u0BA3\u0BC8", saved: "\u0B9A\u0BC7\u0BAE\u0BBF\u0BA4\u0BCD\u0BA4\u0BB5\u0BC8", tracker: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B95\u0BCD \u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1", notifications: "\u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BCD\u0B95\u0BB3\u0BCD", profile: "\u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BAE\u0BCD & \u0B85\u0BAE\u0BC8\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD", menu: "\u0BAA\u0B9F\u0BCD\u0B9F\u0BBF\u0BAF\u0BB2\u0BCD", welcome: "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0B85\u0B9F\u0BC1\u0BA4\u0BCD\u0BA4 \u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0B9F\u0BC1\u0B99\u0BCD\u0B95\u0BB3\u0BCD", sub: "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B86\u0BA4\u0BBE\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BC1\u0B9F\u0BA9\u0BCD \u0B85\u0BB0\u0B9A\u0BC1 \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1\u0BA4\u0BCD \u0BA4\u0B95\u0BB5\u0BB2\u0BCD\u0B95\u0BB3\u0BCD.", open: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BA4\u0BBF\u0BB1\u0BA8\u0BCD\u0BA4\u0BC1\u0BB3\u0BCD\u0BB3\u0BA9", closing: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA4\u0BC7\u0BA4\u0BBF \u0BA8\u0BC6\u0BB0\u0BC1\u0B99\u0BCD\u0B95\u0BC1\u0B95\u0BBF\u0BB1\u0BA4\u0BC1", savedCount: "\u0B9A\u0BC7\u0BAE\u0BBF\u0BA4\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BCD", upcoming: "\u0BB5\u0BB0\u0BB5\u0BBF\u0BB0\u0BC1\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BB3\u0BCD", latest: "\u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD", browse: "\u0BAA\u0BBF\u0BB0\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD", search: "\u0BAA\u0BA4\u0BB5\u0BBF, \u0BA4\u0BC1\u0BB1\u0BC8 \u0B85\u0BB2\u0BCD\u0BB2\u0BA4\u0BC1 \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1 \u0B8E\u0BA3\u0BCD\u0BA3\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0B9F\u0BC1\u0B99\u0BCD\u0B95\u0BB3\u0BCD", region: "\u0BAA\u0BBF\u0BB0\u0BBE\u0BA8\u0BCD\u0BA4\u0BBF\u0BAF\u0BAE\u0BCD", category: "\u0BAA\u0BBF\u0BB0\u0BBF\u0BB5\u0BC1", qualification: "\u0B95\u0BB2\u0BCD\u0BB5\u0BBF\u0BA4\u0BCD\u0BA4\u0B95\u0BC1\u0BA4\u0BBF", all: "\u0B85\u0BA9\u0BC8\u0BA4\u0BCD\u0BA4\u0BC1\u0BAE\u0BCD", central: "\u0B87\u0BA8\u0BCD\u0BA4\u0BBF\u0BAF\u0BBE \u0BAE\u0BC1\u0BB4\u0BC1\u0BB5\u0BA4\u0BC1\u0BAE\u0BCD", tn: "\u0BA4\u0BAE\u0BBF\u0BB4\u0BCD\u0BA8\u0BBE\u0B9F\u0BC1", status: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA \u0BA8\u0BBF\u0BB2\u0BC8", openOnly: "\u0BA4\u0BBF\u0BB1\u0BA8\u0BCD\u0BA4\u0BB5\u0BC8 \u0BAE\u0B9F\u0BCD\u0B9F\u0BC1\u0BAE\u0BCD", allStatuses: "\u0B85\u0BA9\u0BC8\u0BA4\u0BCD\u0BA4\u0BC1 \u0BA8\u0BBF\u0BB2\u0BC8\u0B95\u0BB3\u0BCD", applyBy: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA8\u0BBE\u0BB3\u0BCD", vacancies: "\u0B95\u0BBE\u0BB2\u0BBF\u0BAA\u0BCD\u0BAA\u0BA3\u0BBF\u0BAF\u0BBF\u0B9F\u0B99\u0BCD\u0B95\u0BB3\u0BCD", source: "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B86\u0BA4\u0BBE\u0BB0\u0BAE\u0BCD", lastChecked: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF\u0BAF\u0BBE\u0B95\u0B9A\u0BCD \u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0BA4\u0BCD\u0BA4\u0BA4\u0BC1", save: "\u0B9A\u0BC7\u0BAE\u0BBF", unsave: "\u0B9A\u0BC7\u0BAE\u0BBF\u0BAA\u0BCD\u0BAA\u0BBF\u0BB2\u0BBF\u0BB0\u0BC1\u0BA8\u0BCD\u0BA4\u0BC1 \u0BA8\u0BC0\u0B95\u0BCD\u0B95\u0BC1", details: "\u0BB5\u0BBF\u0BB5\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BCD", noJobs: "\u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", noJobsSub: "\u0BAA\u0BCA\u0BA4\u0BC1 \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0BAE\u0BC2\u0BA9\u0BCD\u0BB1\u0BBE\u0BAE\u0BCD \u0BA4\u0BB0\u0BAA\u0BCD\u0BAA\u0BC1 \u0B86\u0BA4\u0BBE\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BBF\u0BB2\u0BCD \u0B87\u0BB0\u0BC1\u0BA8\u0BCD\u0BA4\u0BC1 \u0BA4\u0B95\u0BB5\u0BB2\u0BCD\u0B95\u0BB3\u0BCD \u0B9A\u0BC7\u0B95\u0BB0\u0BBF\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BC1\u0B95\u0BBF\u0BA9\u0BCD\u0BB1\u0BA9. \u0B92\u0BB5\u0BCD\u0BB5\u0BCA\u0BB0\u0BC1 \u0BB5\u0BBF\u0BB5\u0BB0\u0BA4\u0BCD\u0BA4\u0BC8\u0BAF\u0BC1\u0BAE\u0BCD \u0B9A\u0BAE\u0BCD\u0BAA\u0BA8\u0BCD\u0BA4\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B87\u0BA3\u0BC8\u0BAF\u0BA4\u0BB3\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", demoWarning: "\u0BA4\u0BB1\u0BCD\u0BAA\u0BCB\u0BA4\u0BC1 \u0BA8\u0BC7\u0BB0\u0B9F\u0BBF \u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BAA\u0BA4\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD \u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BB5\u0BBF\u0BB2\u0BCD\u0BB2\u0BC8. \u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B87\u0BA3\u0BC8\u0BAF\u0BA4\u0BB3\u0B99\u0BCD\u0B95\u0BB3\u0BC8 \u0BA8\u0BC7\u0BB0\u0B9F\u0BBF\u0BAF\u0BBE\u0B95\u0BAA\u0BCD \u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", verified: "\u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F\u0BA4\u0BC1", review: "\u0BAE\u0BC0\u0BB3\u0BBE\u0BAF\u0BCD\u0BB5\u0BC1 \u0BA4\u0BC7\u0BB5\u0BC8", notVerified: "\u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BB5\u0BBF\u0BB2\u0BCD\u0BB2\u0BC8", jobDetails: "\u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BB5\u0BBF\u0BB5\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BCD", notification: "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1", apply: "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0BAE\u0BCD", overview: "\u0BAE\u0BC7\u0BB2\u0BCB\u0B9F\u0BCD\u0B9F\u0BAE\u0BCD", eligibilityTitle: "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BA4\u0B95\u0BC1\u0BA4\u0BBF \u0BB5\u0BBF\u0BB5\u0BB0\u0BAE\u0BCD", eligibilitySub: "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BB5\u0BBF\u0BB5\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BC8 \u0B89\u0BB3\u0BCD\u0BB3\u0BBF\u0B9F\u0BC1\u0B99\u0BCD\u0B95\u0BB3\u0BCD. \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD \u0BAE\u0BC1\u0BA4\u0BB1\u0BCD\u0B95\u0B9F\u0BCD\u0B9F\u0BAE\u0BBE\u0BA9\u0BB5\u0BC8; \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BBF\u0BB2\u0BCD \u0B89\u0BB3\u0BCD\u0BB3 \u0BB5\u0BBF\u0BA4\u0BBF\u0B95\u0BB3\u0BC8\u0BAA\u0BCD \u0BAA\u0BCA\u0BB1\u0BC1\u0BA4\u0BCD\u0BA4\u0BB5\u0BC8.", dob: "\u0BAA\u0BBF\u0BB1\u0BA8\u0BCD\u0BA4 \u0BA4\u0BC7\u0BA4\u0BBF", degree: "\u0B95\u0BB2\u0BCD\u0BB5\u0BBF\u0BA4\u0BCD\u0BA4\u0B95\u0BC1\u0BA4\u0BBF", discipline: "\u0BAA\u0B9F\u0BCD\u0B9F\u0BAE\u0BCD / \u0BAA\u0BBF\u0BB0\u0BBF\u0BB5\u0BC1", categoryLabel: "\u0BB5\u0B95\u0BC1\u0BAA\u0BCD\u0BAA\u0BC1", preferredRegion: "\u0BB5\u0BBF\u0BB0\u0BC1\u0BAA\u0BCD\u0BAA\u0BAE\u0BBE\u0BA9 \u0BAA\u0BBF\u0BB0\u0BBE\u0BA8\u0BCD\u0BA4\u0BBF\u0BAF\u0BAE\u0BCD", saveProfile: "\u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BA4\u0BCD\u0BA4\u0BC8\u0B9A\u0BCD \u0B9A\u0BC7\u0BAE\u0BBF", evaluate: "\u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BC1\u0B9F\u0BA9\u0BCD \u0B92\u0BAA\u0BCD\u0BAA\u0BBF\u0B9F\u0BC1", match: "\u0BA4\u0B95\u0BC1\u0BA4\u0BBF \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1", potential: "\u0BA4\u0B95\u0BC1\u0BA4\u0BBF \u0B87\u0BB0\u0BC1\u0B95\u0BCD\u0B95\u0BB2\u0BBE\u0BAE\u0BCD", notEligible: "\u0BA4\u0B95\u0BC1\u0BA4\u0BBF \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", reviewRequired: "\u0BAE\u0BC0\u0BB3\u0BBE\u0BAF\u0BCD\u0BB5\u0BC1 \u0BA4\u0BC7\u0BB5\u0BC8", reason: "\u0B95\u0BBE\u0BB0\u0BA3\u0BAE\u0BCD", noProfile: "\u0BAA\u0BCA\u0BB0\u0BC1\u0BA4\u0BCD\u0BA4\u0BAE\u0BBE\u0BA9 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BC8\u0BAA\u0BCD \u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95 \u0BAE\u0BC1\u0BA4\u0BB2\u0BBF\u0BB2\u0BCD \u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BA4\u0BCD\u0BA4\u0BC8\u0B9A\u0BCD \u0B9A\u0BC7\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", profileSaved: "\u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BAE\u0BCD \u0B87\u0BA8\u0BCD\u0BA4\u0B9A\u0BCD \u0B9A\u0BBE\u0BA4\u0BA9\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0B9A\u0BC7\u0BAE\u0BBF\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F\u0BA4\u0BC1.", events: "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BB3\u0BCD", noEvents: "\u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BA8\u0BBE\u0B9F\u0BCD\u0B95\u0BBE\u0B9F\u0BCD\u0B9F\u0BBF \u0BA8\u0BBF\u0B95\u0BB4\u0BCD\u0BB5\u0BC1\u0B95\u0BB3\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8.", trackerSub: "\u0BB5\u0BBF\u0BB0\u0BC1\u0BAA\u0BCD\u0BAA\u0BAE\u0BCD \u0BAE\u0BC1\u0BA4\u0BB2\u0BCD \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1 \u0BB5\u0BB0\u0BC8 \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B99\u0BCD\u0B95\u0BB3\u0BC8\u0B95\u0BCD \u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", stage: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA \u0BA8\u0BBF\u0BB2\u0BC8", change: "\u0BA8\u0BBF\u0BB2\u0BC8\u0BAF\u0BC8 \u0BAE\u0BBE\u0BB1\u0BCD\u0BB1\u0BC1", addTracker: "\u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0BAA\u0BCD\u0BAA\u0BBF\u0BB2\u0BCD \u0B9A\u0BC7\u0BB0\u0BCD", emptySaved: "\u0B9A\u0BC7\u0BAE\u0BBF\u0BA4\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", emptyTracker: "\u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", emptySub: "\u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC8\u0B9A\u0BCD \u0B9A\u0BC7\u0BAE\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD \u0B85\u0BB2\u0BCD\u0BB2\u0BA4\u0BC1 \u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", reminders: "\u0B89\u0BB3\u0BCD\u0BB3\u0BC2\u0BB0\u0BCD \u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BCD\u0B95\u0BB3\u0BCD", reminderSub: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BCD\u0B95\u0BBE\u0BA9 \u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BC8\u0B9A\u0BCD \u0B9A\u0BBE\u0BA4\u0BA9\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0B85\u0BAE\u0BC8\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", setReminder: "\u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BC1", reminderSet: "\u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BCD \u0B9A\u0BBE\u0BA4\u0BA9\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0B9A\u0BC7\u0BAE\u0BBF\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F\u0BA4\u0BC1", noReminders: "\u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BCD\u0B95\u0BB3\u0BCD \u0B85\u0BAE\u0BC8\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BB5\u0BBF\u0BB2\u0BCD\u0BB2\u0BC8.", language: "\u0BAE\u0BCA\u0BB4\u0BBF", theme: "\u0BA4\u0BCB\u0BB1\u0BCD\u0BB1\u0BAE\u0BCD", light: "\u0B92\u0BB3\u0BBF", dark: "\u0B87\u0BB0\u0BC1\u0BB3\u0BCD", system: "\u0B9A\u0BBE\u0BA4\u0BA9 \u0B85\u0BAE\u0BC8\u0BAA\u0BCD\u0BAA\u0BC1", export: "\u0B8E\u0BA9\u0BA4\u0BC1 \u0BA4\u0BB0\u0BB5\u0BC8 \u0B8F\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BA4\u0BBF \u0B9A\u0BC6\u0BAF\u0BCD", import: "\u0B95\u0BBE\u0BAA\u0BCD\u0BAA\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BB0\u0BA4\u0BBF\u0BAF\u0BC8 \u0B87\u0BB1\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BA4\u0BBF \u0B9A\u0BC6\u0BAF\u0BCD", dataPrivacy: "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BAE\u0BCD, \u0B9A\u0BC7\u0BAE\u0BBF\u0BA4\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BCD \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1 \u0B87\u0BA8\u0BCD\u0BA4\u0B9A\u0BCD \u0B9A\u0BBE\u0BA4\u0BA9\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0B87\u0BB0\u0BC1\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD.", offline: "\u0B86\u0B83\u0BAA\u0BCD\u0BB2\u0BC8\u0BA9\u0BCD \u0BA4\u0BB0\u0BB5\u0BC1", lastSync: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA4\u0BB0\u0BB5\u0BC1 \u0BAA\u0BC1\u0BA4\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1", noUpdate: "\u0BAA\u0BA4\u0BBF\u0BB5\u0BC1 \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", officialNote: "EXAM PULSE \u0B92\u0BB0\u0BC1 \u0BA4\u0BA9\u0BBF\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BA4\u0B95\u0BB5\u0BB2\u0BCD \u0B9A\u0BC6\u0BAF\u0BB2\u0BBF; \u0B85\u0BB0\u0B9A\u0BC1 \u0BA4\u0BC1\u0BB1\u0BC8\u0BAF\u0BCB \u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0B86\u0BA3\u0BC8\u0BAF\u0BAE\u0BCB \u0B85\u0BB2\u0BCD\u0BB2. \u0B87\u0B99\u0BCD\u0B95\u0BC1\u0BB3\u0BCD\u0BB3 \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0BA4\u0BCD \u0BA4\u0B95\u0BB5\u0BB2\u0BCD\u0B95\u0BB3\u0BC8 EXAM PULSE \u0B89\u0BB1\u0BC1\u0BA4\u0BBF\u0BAA\u0BCD\u0BAA\u0B9F\u0BC1\u0BA4\u0BCD\u0BA4\u0BB5\u0BBF\u0BB2\u0BCD\u0BB2\u0BC8. \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0BBF\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD \u0BAE\u0BC1\u0BA9\u0BCD \u0B95\u0BBE\u0BB2\u0BBF\u0BAF\u0BBF\u0B9F\u0B99\u0BCD\u0B95\u0BB3\u0BCD, \u0BA4\u0B95\u0BC1\u0BA4\u0BBF, \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BB3\u0BCD \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA \u0B87\u0BA3\u0BC8\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BC8 \u0B9A\u0BAE\u0BCD\u0BAA\u0BA8\u0BCD\u0BA4\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B87\u0BA3\u0BC8\u0BAF\u0BA4\u0BB3\u0BA4\u0BCD\u0BA4\u0BBF\u0BB2\u0BCD \u0BA8\u0BC0\u0B99\u0BCD\u0B95\u0BB3\u0BC7 \u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD. \u0B87\u0BA8\u0BCD\u0BA4\u0B9A\u0BCD \u0B9A\u0BC6\u0BAF\u0BB2\u0BBF\u0BAF\u0BC8 \u0BAE\u0B9F\u0BCD\u0B9F\u0BC1\u0BAE\u0BCD \u0B95\u0BA3\u0BCD\u0BAE\u0BC2\u0B9F\u0BBF\u0BA4\u0BCD\u0BA4\u0BA9\u0BAE\u0BBE\u0B95 \u0BA8\u0BAE\u0BCD\u0BAA \u0BB5\u0BC7\u0BA3\u0BCD\u0B9F\u0BBE\u0BAE\u0BCD.", back: "\u0BAA\u0BBF\u0BA9\u0BCD\u0BA9\u0BBE\u0BB2\u0BCD", allIndia: "\u0B87\u0BA8\u0BCD\u0BA4\u0BBF\u0BAF\u0BBE \u0BAE\u0BC1\u0BB4\u0BC1\u0BB5\u0BA4\u0BC1\u0BAE\u0BCD", state: "\u0BAE\u0BBE\u0BA8\u0BBF\u0BB2\u0BAE\u0BCD", salary: "\u0B9A\u0BAE\u0BCD\u0BAA\u0BB3\u0BAE\u0BCD", age: "\u0BB5\u0BAF\u0BA4\u0BC1 \u0BB5\u0BB0\u0BAE\u0BCD\u0BAA\u0BC1", fees: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B95\u0BCD \u0B95\u0B9F\u0BCD\u0B9F\u0BA3\u0BAE\u0BCD", selection: "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0BB1\u0BC8", dates: "\u0BAE\u0BC1\u0B95\u0BCD\u0B95\u0BBF\u0BAF \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BB3\u0BCD", qualificationReq: "\u0B95\u0BB2\u0BCD\u0BB5\u0BBF\u0BA4\u0BCD\u0BA4\u0B95\u0BC1\u0BA4\u0BBF", eligibilityReq: "\u0BA4\u0B95\u0BC1\u0BA4\u0BBF \u0BA8\u0BBF\u0BAA\u0BA8\u0BCD\u0BA4\u0BA9\u0BC8\u0B95\u0BB3\u0BCD", noInfo: "\u0B95\u0B9F\u0BCD\u0B9F\u0BAE\u0BC8\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BA4\u0BB0\u0BB5\u0BBF\u0BB2\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8 \u2014 \u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC8\u0BAA\u0BCD \u0BAA\u0B9F\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD.", searchEmpty: "\u0BAA\u0BCA\u0BB0\u0BC1\u0BA4\u0BCD\u0BA4\u0BAE\u0BBE\u0BA9 \u0BB5\u0BC7\u0BB2\u0BC8 \u0B87\u0BB2\u0BCD\u0BB2\u0BC8. \u0BB5\u0B9F\u0BBF\u0B95\u0B9F\u0BCD\u0B9F\u0BBF\u0B95\u0BB3\u0BC8 \u0BAE\u0BBE\u0BB1\u0BCD\u0BB1\u0BBF\u0BAA\u0BCD \u0BAA\u0BBE\u0BB0\u0BC1\u0B99\u0BCD\u0B95\u0BB3\u0BCD.", newReminder: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BCD\u0B95\u0BBE\u0BA9 \u0BA8\u0BBF\u0BA9\u0BC8\u0BB5\u0BC2\u0B9F\u0BCD\u0B9F\u0BB2\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0B9A\u0BC6\u0BAF\u0BCD\u0B95", daysBefore: "\u0B95\u0B9F\u0BC8\u0B9A\u0BBF\u0BA4\u0BCD \u0BA4\u0BC7\u0BA4\u0BBF\u0B95\u0BCD\u0B95\u0BC1 \u0BAE\u0BC1\u0BA9\u0BCD \u0BA8\u0BBE\u0B9F\u0BCD\u0B95\u0BB3\u0BCD", oneDay: "1 \u0BA8\u0BBE\u0BB3\u0BCD", threeDays: "3 \u0BA8\u0BBE\u0B9F\u0BCD\u0B95\u0BB3\u0BCD", sevenDays: "7 \u0BA8\u0BBE\u0B9F\u0BCD\u0B95\u0BB3\u0BCD", reminderPermission: "\u0B89\u0BB2\u0BBE\u0BB5\u0BBF \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD \u0BB5\u0BBF\u0BB0\u0BC1\u0BAA\u0BCD\u0BAA\u0BAE\u0BBE\u0BA9\u0BB5\u0BC8. \u0BAA\u0BBF\u0BA9\u0BCD\u0BA9\u0BA3\u0BBF\u0BAF\u0BBF\u0BB2\u0BCD \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1 \u0BB5\u0BB0\u0BC1\u0BAE\u0BCD \u0B8E\u0BA9 \u0B89\u0BB1\u0BC1\u0BA4\u0BBF \u0B87\u0BB2\u0BCD\u0BB2\u0BC8.", unknown: "\u0BA4\u0B95\u0BB5\u0BB2\u0BCD \u0B87\u0BB2\u0BCD\u0BB2\u0BC8", profileName: "\u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0BA4\u0BBE\u0BB0\u0BB0\u0BCD \u0B9A\u0BC1\u0BAF\u0BB5\u0BBF\u0BB5\u0BB0\u0BAE\u0BCD", statusPublished: "\u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F\u0BA4\u0BC1", disclaimer: "\u0BAE\u0BC1\u0BA4\u0BB1\u0BCD\u0B95\u0B9F\u0BCD\u0B9F \u0BAA\u0BCA\u0BB0\u0BC1\u0BA4\u0BCD\u0BA4\u0BAE\u0BCD \u0BAE\u0B9F\u0BCD\u0B9F\u0BC1\u0BAE\u0BC7. \u0B87\u0BB1\u0BC1\u0BA4\u0BBF \u0BA4\u0B95\u0BC1\u0BA4\u0BBF\u0BAF\u0BC8 \u0B86\u0B9F\u0BCD\u0B9A\u0BC7\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BA8\u0BBF\u0BB1\u0BC1\u0BB5\u0BA9\u0BAE\u0BCD \u0BA4\u0BC0\u0BB0\u0BCD\u0BAE\u0BBE\u0BA9\u0BBF\u0B95\u0BCD\u0B95\u0BC1\u0BAE\u0BCD." }
    };
    var t = (k) => dict[state.lang]?.[k] ?? dict.en[k] ?? k;
    var esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
    var fmt = (d) => d ? (/* @__PURE__ */ new Date(d + "T00:00:00")).toLocaleDateString(state.lang === "ta" ? "ta-IN" : "en-IN", { day: "numeric", month: "short", year: "numeric" }) : t("unknown");
    function loadLocal() {
      try {
        const x = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
        state.lang = x.lang || "en";
        state.theme = x.theme || "system";
        state.saved = Array.isArray(x.saved) ? x.saved : [];
        state.tracker = x.tracker || {};
        state.reminders = x.reminders || [];
        state.profile = x.profile || null;
        state.reminders = x.reminders || [];
      } catch {
      }
    }
    function persist() {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ lang: state.lang, theme: state.theme, saved: state.saved, tracker: state.tracker, profile: state.profile, reminders: state.reminders || [] }));
    }
    async function fetchJsonWithTimeout(url, timeoutMs = 1e4) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const response = await fetch(url, { cache: "no-store", signal: controller.signal });
        if (!response.ok) throw Error("HTTP " + response.status + " for " + url);
        return await response.json();
      } finally {
        clearTimeout(timer);
      }
    }
    function extractPublishedJobs(feed) {
      if (!feed || !Array.isArray(feed.jobs)) throw Error("Invalid vacancy feed: jobs array missing");
      return feed.jobs.filter((j) => j && j.status !== "rejected" && j.status !== "expired" && j.status !== "closed");
    }
    async function loadData() {
      state.dataMeta.loading = true;
      state.dataMeta.error = null;
      let nativeCached = null, selectedFeed = null, selectedJobs = [];
      try {
        if (window.ExamPulseSync) {
          try {
            const cached = await window.ExamPulseSync.getCachedFeed();
            if (cached?.feed) {
              const parsed = JSON.parse(cached.feed);
              if (Array.isArray(parsed.jobs) && parsed.jobs.length) nativeCached = parsed;
            }
          } catch (e) {
            console.warn("Native cache unavailable", e);
          }
        }
        const feedSources = [
          ["Live official feed", "https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-jobs.json?refresh=" + Date.now()],
          ["Bundled offline feed", "./data/published-jobs.json?build=0.8.1"]
        ];
        for (const [label, url] of feedSources) {
          try {
            const feed = await fetchJsonWithTimeout(url);
            const jobs = extractPublishedJobs(feed);
            if (jobs.length) {
              selectedFeed = feed;
              selectedJobs = jobs;
              state.dataMeta.source = label;
              break;
            }
            console.warn(label + " returned no published jobs; trying next source.");
          } catch (error) {
            console.warn(label + " unavailable:", error);
          }
        }
        if (!selectedJobs.length && nativeCached) {
          const jobs = extractPublishedJobs(nativeCached);
          if (jobs.length) {
            selectedFeed = nativeCached;
            selectedJobs = jobs;
            state.dataMeta.source = "Android background cache";
          }
        }
        if (selectedJobs.length) {
          state.jobs = selectedJobs;
          state.dataMeta.lastCheck = selectedFeed.generated_at || null;
          if (window.ExamPulseSync) window.ExamPulseSync.cacheFeed({ feed: JSON.stringify(selectedFeed), updatedAt: selectedFeed.generated_at || "" }).catch(() => {
          });
        } else if (!state.jobs.length) {
          state.dataMeta.error = "The official vacancy feed could not be loaded. Check your connection and tap Refresh.";
          state.dataMeta.source = "Feed unavailable";
        }
      } catch (error) {
        console.error("Vacancy feed loading failed:", error);
        if (!state.jobs.length) state.dataMeta.error = "The official vacancy feed could not be loaded. Tap Refresh to try again.";
      } finally {
        state.dataMeta.loading = false;
      }
      const paths = [["events", "./data/exam-calendar.json"], ["categories", "./data/categories.json"], ["sources", "./data/sources.json"], ["sourceChecks", "./data/source-checks.json"], ["results", "https://raw.githubusercontent.com/mahaveerfamily1224-cpu/EXAM-PULSE/main/app/data/published-results.json?refresh=" + Date.now()]];
      for (const [key, url] of paths) {
        try {
          const data = await fetchJsonWithTimeout(url, 7e3);
          const field = { events: "events", categories: "categories", sources: "sources", sourceChecks: "checks", results: "results" }[key];
          state[key] = Array.isArray(data[field]) ? data[field] : [];
        } catch (error) {
          console.warn("Could not load " + key, error);
          if (!Array.isArray(state[key])) state[key] = [];
        }
      }
    }
    function pageHead(title, sub, action = "") {
      return '<div class="page-head"><div><div class="eyebrow">EXAM PULSE / ' + esc(t(state.page)) + "</div><h1>" + title + "</h1><p>" + sub + "</p></div>" + action + "</div>";
    }
    function notice(text) {
      return '<div class="notice"><strong>\u24D8 ' + t("officialNote") + "</strong>" + text + "</div>";
    }
    function getJob(id) {
      return state.jobs.find((j) => j.id === id);
    }
    function jobTitle(j) {
      return j.post_title || j.title || t("unknown");
    }
    function deadline(j) {
      return j.application_end || j.last_date || "";
    }
    function applicationStatus(j) {
      return window.ExamPulseApplicationState(j);
    }
    function isOpen(j) {
      return applicationStatus(j) === "open";
    }
    function isUpcoming(j) {
      return applicationStatus(j) === "upcoming";
    }
    function isClosed(j) {
      return applicationStatus(j) === "closed";
    }
    function isClosingSoon(j) {
      const d = deadline(j);
      if (!d || !isOpen(j)) return false;
      const days = (/* @__PURE__ */ new Date(d + "T23:59:59") - /* @__PURE__ */ new Date()) / 864e5;
      return days >= 0 && days <= 7;
    }
    function eligibilityText(j) {
      return [j.eligibility_summary, j.age_note, j.experience_note, j.category_note, j.discipline_required ? "Discipline: " + j.discipline_required : ""].filter(Boolean).join(" \xB7 ");
    }
    function card(j) {
      const saved2 = state.saved.includes(j.id);
      const eligibility2 = eligibilityText(j);
      return '<article class="job-card"><div class="job-main"><div><div class="job-badges">' + (isClosingSoon(j) ? '<span class="chip amber">Closing soon</span>' : "") + (isUpcoming(j) ? '<span class="chip amber">Opens soon</span>' : "") + '<span class="chip">' + esc(j.region === "TN" ? t("tn") : j.region === "IN" ? t("central") : j.region || t("unknown")) + '</span></div><h3 class="job-title">' + esc(jobTitle(j)) + '</h3><div class="job-org">' + esc(j.organization || "") + '</div><div class="job-meta">' + (j.vacancies != null ? '<span class="chip">' + t("vacancies") + ": " + esc(j.vacancies) + "</span>" : "") + "</div>" + (j.qualification_summary ? '<div class="job-qualification"><b>' + t("qualificationReq") + ":</b> " + esc(j.qualification_summary) + "</div>" : "") + (eligibility2 ? '<div class="job-eligibility"><b>' + t("eligibilityReq") + ":</b> " + esc(eligibility2) + "</div>" : "") + '</div><div class="job-side"><div class="deadline">' + t("applyBy") + ": <b>" + fmt(deadline(j)) + '</b></div><div class="card-actions"><button class="secondary-btn" data-detail="' + esc(j.id) + '">' + t("details") + '</button><button class="save-btn" data-save="' + esc(j.id) + '">' + (saved2 ? "\u2605" : "\u2606") + "</button></div></div></div></article>";
    }
    function empty(icon, title, sub) {
      return '<div class="empty-state"><div class="empty-icon">' + icon + "</div><strong>" + title + "</strong><span>" + sub + "</span></div>";
    }
    function home() {
      const open = state.jobs.filter(isOpen);
      const upcoming = state.jobs.filter(isUpcoming);
      const closing = open.filter((j) => deadline(j) && (/* @__PURE__ */ new Date(deadline(j) + "T23:59:59") - /* @__PURE__ */ new Date()) / 864e5 <= 7);
      const refresh = '<button class="secondary-btn" id="refresh-jobs">\u21BB Refresh listings</button>';
      let listContent = "";
      if (open.length) listContent = open.slice(0, 6).map(card).join("");
      else if (state.dataMeta.loading) listContent = empty("\u25CC", "Loading open vacancies", "Collecting current listings from recruitment sources\u2026");
      else if (state.dataMeta.error) listContent = empty("\u21BB", "Could not load vacancies", state.dataMeta.error);
      else if (state.jobs.length) listContent = empty("\u2713", "No currently open applications", "Check Closed Vacancies for previous notices.");
      else listContent = empty("\u2315", t("noJobs"), t("noJobsSub"));
      return pageHead(t("welcome"), t("sub"), refresh + '<button class="primary-btn" data-page="explore">\uFF0B ' + t("explore") + "</button>") + '<div class="stats-grid"><div class="stat-card"><div class="stat-top">' + t("open") + '</div><div class="stat-number">' + open.length + '</div></div><div class="stat-card"><div class="stat-top">Opening soon</div><div class="stat-number">' + upcoming.length + '</div></div><div class="stat-card"><div class="stat-top">' + t("closing") + '</div><div class="stat-number">' + closing.length + '</div></div><div class="stat-card"><div class="stat-top">' + t("savedCount") + '</div><div class="stat-number">' + state.saved.length + '</div></div></div><section class="panel"><div class="panel-head"><h2>' + t("latest") + '</h2><button class="text-link" data-page="explore">' + t("viewAll") + '</button></div><div class="job-list">' + listContent + "</div></section>" + (upcoming.length ? '<section class="panel"><div class="panel-head"><h2>Opening soon</h2><span class="chip">' + upcoming.length + '</span></div><div class="job-list">' + upcoming.slice(0, 4).map(card).join("") + "</div></section>" : "") + '<section class="panel"><div class="panel-head"><h2>' + t("browse") + '</h2></div><div class="category-grid">' + state.categories.map((c) => '<button class="category" data-cat="' + esc(c.id) + '"><b>' + esc(state.lang === "ta" ? c.name_ta : c.name_en) + "</b><small>" + t("explore") + " \u2192</small></button>").join("") + "</div></section>";
    }
    function explore() {
      const refresh = '<button class="secondary-btn" id="refresh-jobs">\u21BB Refresh listings</button>';
      return pageHead(t("explore"), t("sub"), refresh) + '<section class="panel"><div class="search-row"><input class="search-input" id="q" value="' + esc(state.query) + '" placeholder="' + t("search") + '"></div><div class="filter-row"><select id="f-region"><option value="">' + t("region") + ": " + t("all") + '</option><option value="IN">India</option><option value="TN">Tamil Nadu</option></select><select id="f-category"><option value="">' + t("category") + ": " + t("all") + "</option>" + state.categories.map((c) => '<option value="' + esc(c.id) + '">' + esc(c.name_en) + "</option>").join("") + '</select><select id="f-status"><option value="open">' + t("openOnly") + '</option><option value="upcoming">Opening soon</option><option value="closed">Closed</option><option value="all">' + t("allStatuses") + '</option></select></div><div id="job-results" class="job-list">' + renderJobResults() + "</div></section>";
    }
    function renderJobResults() {
      const q = state.query.toLowerCase();
      const list = state.jobs.filter((j) => (!q || (jobTitle(j) + " " + (j.organization || "") + " " + (j.notification_number || "")).toLowerCase().includes(q)) && (!state.filters.region || j.region === state.filters.region) && (!state.filters.category || j.category === state.filters.category) && (state.filters.status === "all" || (state.filters.status === "closed" ? isClosed(j) : state.filters.status === "upcoming" ? isUpcoming(j) : isOpen(j))));
      return list.length ? list.map(card).join("") : empty("\u2315", t("searchEmpty"), t("noJobsSub"));
    }
    function detail() {
      const j = getJob(state.selectedJob);
      if (!j) return pageHead(t("jobDetails"), t("noJobs")) + empty("\u2315", t("noJobs"), t("noJobsSub"));
      const field = (label, value) => '<div class="detail-field"><small>' + label + "</small><strong>" + esc(value || t("noInfo")) + "</strong></div>";
      return pageHead(t("jobDetails"), esc(j.organization || ""), '<button class="secondary-btn" data-page="explore">\u2190 ' + t("back") + "</button>") + '<section class="panel"><div class="job-badges"><span class="chip amber"></span><span class="chip">' + esc(j.region === "TN" ? t("tn") : t("central")) + "</span></div><h2>" + esc(jobTitle(j)) + "</h2><p>" + esc(j.organization || "") + '</p><div class="detail-grid">' + field(t("vacancies"), j.vacancies) + field(t("applyBy"), fmt(deadline(j))) + field(t("qualificationReq"), j.qualification_summary) + field(t("eligibilityReq"), eligibilityText(j)) + field(t("age"), j.age_min != null || j.age_max != null ? (j.age_min ?? "\u2014") + " \u2013 " + (j.age_max ?? "\u2014") : "") + field(t("salary"), j.salary_summary) + field(t("fees"), j.application_fee_summary) + field(t("selection"), j.selection_process) + field(t("source"), "Recruiting authority links are provided below.") + field(t("lastChecked"), j.last_checked_at ? new Date(j.last_checked_at).toLocaleString() : "") + '</div><div class="detail-actions">' + (j.official_notification_url ? '<a class="primary-btn" target="_blank" rel="noopener" href="' + esc(j.official_notification_url) + '">' + t("notification") + " \u2197</a>" : "") + (j.application_url ? '<a class="secondary-btn" target="_blank" rel="noopener" href="' + esc(j.application_url) + '">' + t("apply") + " \u2197</a>" : "") + '<button class="secondary-btn" data-track="' + esc(j.id) + '">' + t("addTracker") + '</button><button class="secondary-btn" data-remind="' + esc(j.id) + '">' + t("setReminder") + '</button><button class="secondary-btn" data-save="' + esc(j.id) + '">' + (state.saved.includes(j.id) ? t("unsave") : t("save")) + "</button></div></section>" + notice(t("disclaimer"));
    }
    function eligibility() {
      const p = state.profile || {};
      return pageHead(t("eligibilityTitle"), t("eligibilitySub")) + '<section class="panel"><form id="profile-form"><div class="form-grid"><div class="field"><label>' + t("dob") + '</label><input type="date" name="dob" value="' + esc(p.dob || "") + '" required></div><div class="field"><label>' + t("degree") + '</label><select name="qualification"><option value="">' + t("all") + "</option>" + ["10th pass", "12th pass", "Diploma", "Graduate", "Postgraduate", "PhD"].map((x) => "<option " + (p.qualification === x ? "selected" : "") + ">" + x + "</option>").join("") + '</select></div><div class="field"><label>' + t("discipline") + '</label><input name="discipline" value="' + esc(p.discipline || "") + '" placeholder="e.g. Computer Science"></div><div class="field"><label>' + t("categoryLabel") + '</label><select name="category">' + ["General", "EWS", "OBC", "SC", "ST"].map((x) => "<option " + (p.category === x ? "selected" : "") + ">" + x + "</option>").join("") + '</select></div><div class="field"><label>' + t("preferredRegion") + '</label><select name="region"><option value="TN" ' + (p.region === "TN" ? "selected" : "") + '>Tamil Nadu</option><option value="IN" ' + (p.region === "IN" ? "selected" : "") + '>All India</option></select></div></div><div class="form-actions"><button class="primary-btn" type="submit">' + t("saveProfile") + '</button><button class="secondary-btn" type="button" id="run-match">' + t("evaluate") + '</button></div></form><div id="match-results"></div></section>' + notice(t("disclaimer"));
    }
    function ageOn(dob, cutoff) {
      if (!dob || !cutoff) return null;
      const d = new Date(dob), c = new Date(cutoff);
      let a = c.getFullYear() - d.getFullYear();
      if (c.getMonth() < d.getMonth() || c.getMonth() === d.getMonth() && c.getDate() < d.getDate()) a--;
      return a;
    }
    function calendar() {
      const events = state.events.slice().sort((a, b) => (a.date || "").localeCompare(b.date || ""));
      return pageHead(t("calendar"), t("events")) + '<section class="panel"><div class="calendar-list">' + (events.length ? events.map((e) => '<div class="calendar-item"><div class="date-block"><b>' + esc((e.date || "").slice(8, 10) || "\u2014") + "</b><small>" + esc((e.date || "").slice(5, 7) || "\u2014") + '</small></div><div class="calendar-copy"><strong>' + esc(e.title || e.event_type || "") + "</strong><small>" + esc(e.organization || "") + " \xB7 " + fmt(e.date) + "</small></div></div>").join("") : empty("\u25A6", t("noEvents"), t("noJobsSub"))) + "</div></section>";
    }
    function closed() {
      const list = state.jobs.filter(isClosed);
      return pageHead(t("closed"), t("closedSub")) + '<section class="panel"><div class="job-list">' + (list.length ? list.map(card).join("") : empty("\u2713", "No closed vacancies", "Expired applications will appear here automatically.")) + "</div></section>";
    }
    function results() {
      const items = state.results.filter((x) => x && ["published", "verified"].includes(x.status));
      const title = state.lang === "ta" ? "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD" : "Exam results";
      const sub = state.lang === "ta" ? "\u0BAA\u0BCA\u0BA4\u0BC1 \u0B86\u0BA4\u0BBE\u0BB0\u0B99\u0BCD\u0B95\u0BB3\u0BBF\u0BB2\u0BCD \u0B87\u0BB0\u0BC1\u0BA8\u0BCD\u0BA4\u0BC1 \u0B9A\u0BC7\u0B95\u0BB0\u0BBF\u0B95\u0BCD\u0B95\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD, \u0BAE\u0BA4\u0BBF\u0BAA\u0BCD\u0BAA\u0BC6\u0BA3\u0BCD \u0B85\u0B9F\u0BCD\u0B9F\u0BC8\u0B95\u0BB3\u0BCD \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1\u0BAA\u0BCD \u0BAA\u0B9F\u0BCD\u0B9F\u0BBF\u0BAF\u0BB2\u0BCD \u0B87\u0BA3\u0BC8\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD. \u0B9A\u0BAE\u0BCD\u0BAA\u0BA8\u0BCD\u0BA4\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0B86\u0BA3\u0BC8\u0BAF\u0BA4\u0BCD\u0BA4\u0BBF\u0B9F\u0BAE\u0BCD \u0BA8\u0BC7\u0BB0\u0B9F\u0BBF\u0BAF\u0BBE\u0B95\u0B9A\u0BCD \u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD." : "Result notices, scorecards and selection-list links collected from public sources. Verify directly with the recruiting authority.";
      const body = items.length ? items.map((x) => '<article class="job-card"><div class="job-badges"><span class="chip teal">' + esc((x.result_type || "result").replaceAll("_", " ")) + '</span><span class="chip">' + esc(x.region || "IN") + "</span></div><h3>" + esc(x.exam_name || x.title || "Exam result") + "</h3><p>" + esc(x.organization || x.source_name || "Official recruiting authority") + "</p><p>" + esc(x.stage || "Result published") + (x.publication_date ? " \xB7 " + esc(x.publication_date) : "") + '</p><a class="primary-btn" target="_blank" rel="noopener" href="' + esc(x.official_url || "#") + '">' + (state.lang === "ta" ? "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC8\u0BAA\u0BCD \u0BAA\u0BBE\u0BB0\u0BCD\u0B95\u0BCD\u0B95" : "View official result") + " \u2197</a></article>").join("") : empty("\u2713", state.lang === "ta" ? "\u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD \u0B87\u0BA9\u0BCD\u0BA9\u0BC1\u0BAE\u0BCD \u0B95\u0BBF\u0B9F\u0BC8\u0B95\u0BCD\u0B95\u0BB5\u0BBF\u0BB2\u0BCD\u0BB2\u0BC8" : "No result updates found yet", state.lang === "ta" ? "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5\u0BAE\u0BBE\u0B95 \u0B9A\u0BB0\u0BBF\u0BAA\u0BBE\u0BB0\u0BCD\u0BA4\u0BCD\u0BA4 \u0BAA\u0BBF\u0BB1\u0B95\u0BC1 \u0BAE\u0BC1\u0B9F\u0BBF\u0BB5\u0BC1\u0B95\u0BB3\u0BCD \u0B87\u0B99\u0BCD\u0B95\u0BC7 \u0BA4\u0BCB\u0BA9\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD." : "Some result links may be unverified. Check the recruiting authority\u2019s official website before relying on them.");
      return pageHead(title, sub) + '<section class="panel"><div class="job-list">' + body + "</div></section>";
    }
    function saved() {
      const list = state.jobs.filter((j) => state.saved.includes(j.id));
      return pageHead(t("saved"), t("emptySub")) + '<section class="panel"><div class="job-list">' + (list.length ? list.map(card).join("") : empty("\u2606", t("emptySaved"), t("emptySub"))) + "</div></section>";
    }
    function tracker() {
      const list = state.jobs.filter((j) => state.tracker[j.id]);
      return pageHead(t("tracker"), t("trackerSub")) + '<section class="panel"><div class="job-list">' + (list.length ? list.map((j) => '<article class="job-card"><h3>' + esc(jobTitle(j)) + "</h3><p>" + esc(j.organization || "") + "</p><label>" + t("stage") + '</label><select data-stage="' + esc(j.id) + '">' + stages.map((s) => "<option " + (state.tracker[j.id] === s ? "selected" : "") + ">" + s + "</option>").join("") + '</select><button class="text-link" data-detail="' + esc(j.id) + '">' + t("details") + "</button></article>").join("") : empty("\u25A4", t("emptyTracker"), t("emptySub"))) + "</div></section>";
    }
    function reminders() {
      const rows = state.reminders || [];
      return pageHead(t("reminders"), t("reminderSub")) + notice(t("reminderPermission")) + '<section class="panel">' + (rows.length ? rows.map((r) => '<div class="settings-row"><div><strong>' + esc(r.title) + "</strong><small>" + fmt(r.date) + " \xB7 " + esc(r.days) + " " + t("daysBefore") + '</small></div><button class="secondary-btn" data-remove-reminder="' + esc(r.id) + '">\xD7</button></div>').join("") : empty("\u25F7", t("noReminders"), t("reminderSub"))) + "</section>";
    }
    function render() {
      document.getElementById("side-nav").innerHTML = '<div class="nav-label">' + t("menu") + "</div>" + [["home", "\u2302"], ["explore", "\u2315"], ["results", "\u25A3"], ["closed", "\u2713"], ["eligibility", "\u2713"], ["calendar", "\u25A6"], ["saved", "\u2606"], ["tracker", "\u25A4"], ["notifications", "\u25F7"], ["profile", "\u2699"]].map(([k, i]) => '<button class="nav-link ' + (state.page === k ? "active" : "") + '" data-page="' + k + '"><span class="nav-icon">' + i + "</span><span>" + t(k) + "</span></button>").join("");
      document.getElementById("bottom-nav").innerHTML = [["home", "\u2302"], ["explore", "\u2315"], ["results", "\u25A3"], ["closed", "\u2713"], ["eligibility", "\u2713"], ["calendar", "\u25A6"], ["profile", "\u2699"]].map(([k, i]) => '<button class="nav-link ' + (state.page === k ? "active" : "") + '" data-page="' + k + '"><span class="nav-icon">' + i + "</span><span>" + t(k) + "</span></button>").join("");
      document.getElementById("page-name").textContent = t(state.page);
      const views = { home, explore, results, closed, eligibility, calendar, saved, tracker, notifications: reminders, profile, detail };
      document.getElementById("view").innerHTML = notice("") + (views[state.page] || home)();
      document.body.dataset.theme = state.theme;
      document.documentElement.lang = state.lang;
      document.getElementById("language-toggle").textContent = state.lang === "en" ? "\u0BA4\u0BAE\u0BBF\u0BB4\u0BCD" : "English";
      const ts = document.getElementById("theme-select");
      if (ts) ts.value = state.theme;
      wire();
    }
    function safeRender() {
      try {
        render();
      } catch (error) {
        console.error("EXAM PULSE render failed:", error);
        const root = document.getElementById("view");
        if (root) root.innerHTML = '<section class="panel" role="alert"><h1>Unable to display this screen</h1><p>Please close and reopen EXAM PULSE. If this continues, share error code APP_RENDER_ERROR with support.</p></section>';
      }
    }
    function toast(s) {
      const el = document.getElementById("toast");
      el.textContent = s;
      el.classList.add("show");
      setTimeout(() => el.classList.remove("show"), 2200);
    }
    function openDetail(id) {
      state.selectedJob = id;
      go("detail");
    }
    function save(id) {
      state.saved = state.saved.includes(id) ? state.saved.filter((x) => x !== id) : [...state.saved, id];
      persist();
      render();
    }
    function track(id) {
      state.tracker[id] = state.tracker[id] || "Interested";
      persist();
      go("tracker");
    }
    function exportData() {
      const blob = new Blob([JSON.stringify({ version: 1, profile: state.profile, saved: state.saved, tracker: state.tracker, reminders: state.reminders || [] }, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "exam-pulse-backup.json";
      a.click();
      URL.revokeObjectURL(a.href);
    }
    function importData(file) {
      const r = new FileReader();
      r.onload = () => {
        try {
          const x = JSON.parse(r.result);
          if (x.version !== 1) throw Error("Unsupported backup");
          state.profile = x.profile || null;
          state.saved = Array.isArray(x.saved) ? x.saved : [];
          state.tracker = x.tracker || {};
          state.reminders = x.reminders || [];
          persist();
          render();
          toast("Backup imported");
        } catch (e) {
          toast("Invalid EXAM PULSE backup");
        }
      };
      r.readAsText(file);
    }
    function addReminder(id) {
      const j = getJob(id);
      const date = deadline(j);
      if (!date) {
        toast(t("noInfo"));
        return;
      }
      const raw = window.prompt(t("newReminder") + " (1, 3, 7)", "3");
      if (raw === null) return;
      const days = Number(raw);
      if (![1, 3, 7].includes(days)) {
        toast("Choose 1, 3 or 7");
        return;
      }
      state.reminders = state.reminders || [];
      state.reminders = state.reminders.filter((r) => r.id !== id);
      state.reminders.push({ id, title: jobTitle(j), date, days, notified: false });
      persist();
      toast(t("reminderSet"));
    }
    function wire() {
      document.querySelectorAll("[data-page]").forEach((b) => b.onclick = () => go(b.dataset.page));
      document.querySelectorAll("[data-detail]").forEach((b) => b.onclick = () => openDetail(b.dataset.detail));
      document.querySelectorAll("[data-save]").forEach((b) => b.onclick = () => save(b.dataset.save));
      document.querySelectorAll("[data-track]").forEach((b) => b.onclick = () => track(b.dataset.track));
      document.querySelectorAll("[data-remind]").forEach((b) => b.onclick = () => addReminder(b.dataset.remind));
      document.querySelectorAll("[data-cat]").forEach((b) => b.onclick = () => {
        state.filters.category = b.dataset.cat;
        state.page = "explore";
        render();
        const el = document.getElementById("f-category");
        if (el) el.value = b.dataset.cat;
        filter();
      });
      const q = document.getElementById("q");
      if (q) q.oninput = () => {
        state.query = q.value;
        filter();
      };
      [["f-region", "region"], ["f-category", "category"], ["f-status", "status"]].forEach(([id, k]) => {
        const el = document.getElementById(id);
        if (el) {
          el.value = state.filters[k];
          el.onchange = () => {
            state.filters[k] = el.value;
            filter();
          };
        }
      });
      const pf = document.getElementById("profile-form");
      if (pf) pf.onsubmit = (e) => {
        e.preventDefault();
        state.profile = Object.fromEntries(new FormData(pf));
        persist();
        toast(t("profileSaved"));
        runMatch();
      };
      const rm = document.getElementById("run-match");
      if (rm) rm.onclick = runMatch;
      document.querySelectorAll("[data-stage]").forEach((el) => el.onchange = () => {
        state.tracker[el.dataset.stage] = el.value;
        persist();
        toast("Application stage updated");
      });
      const lt = document.getElementById("lang-toggle");
      if (lt) lt.onclick = () => {
        state.lang = state.lang === "en" ? "ta" : "en";
        persist();
        render();
      };
      const th = document.getElementById("theme-select");
      if (th) th.onchange = () => {
        state.theme = th.value;
        persist();
        render();
      };
      const ex = document.getElementById("export-data");
      if (ex) ex.onclick = exportData;
      const im = document.getElementById("import-data");
      if (im) im.onchange = () => im.files[0] && importData(im.files[0]);
      document.querySelectorAll("[data-remove-reminder]").forEach((b) => b.onclick = () => {
        state.reminders = state.reminders.filter((x) => x.id !== b.dataset.removeReminder);
        persist();
        render();
      });
      const refreshButton = document.getElementById("refresh-jobs");
      if (refreshButton) refreshButton.onclick = () => {
        refreshButton.disabled = true;
        refreshButton.textContent = "Refreshing\u2026";
        loadData().finally(safeRender);
      };
      const pushButton = document.getElementById("enable-push");
      if (pushButton) pushButton.onclick = () => window.enableExamPulseNotifications?.();
    }
    function filter() {
      const box = document.getElementById("job-results");
      if (box) box.innerHTML = renderJobResults();
      wireCards();
    }
    function wireCards() {
      document.querySelectorAll("[data-detail]").forEach((b) => b.onclick = () => openDetail(b.dataset.detail));
      document.querySelectorAll("[data-save]").forEach((b) => b.onclick = () => save(b.dataset.save));
    }
    document.getElementById("language-toggle").onclick = () => {
      state.lang = state.lang === "en" ? "ta" : "en";
      persist();
      render();
    };
    document.getElementById("theme-toggle").onclick = () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      persist();
      render();
    };
    document.getElementById("profile-shortcut").onclick = () => go("profile");
    document.getElementById("menu-toggle").onclick = () => document.querySelector(".sidebar").classList.toggle("open");
    window.addEventListener("visibilitychange", () => {
      if (!document.hidden) loadData().then(safeRender);
    });
    window.addEventListener("examPulseSyncRequested", () => loadData().then(safeRender));
    loadLocal();
    checkDueReminders();
    safeRender();
    loadData().finally(safeRender);
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("./sw.js").catch(() => {
    });
    function profile() {
      const ta = state.lang === "ta";
      const push = window.EXAM_PULSE_FCM_ENABLED ? '<div class="settings-row"><div><strong>' + (ta ? "\u0BAA\u0BC1\u0BA4\u0BBF\u0BAF \u0BB5\u0BC7\u0BB2\u0BC8 \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC1\u0B95\u0BB3\u0BCD" : "New job alerts") + "</strong><small>" + (ta ? "\u0BAA\u0BC1\u0BA4\u0BBF\u0BAF \u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BCD \u0BB5\u0BC6\u0BB3\u0BBF\u0BAF\u0BBF\u0B9F\u0BAA\u0BCD\u0BAA\u0B9F\u0BC1\u0BAE\u0BCD \u0BAA\u0BCB\u0BA4\u0BC1 \u0B85\u0BB1\u0BBF\u0BB5\u0BBF\u0BAA\u0BCD\u0BAA\u0BC8\u0BAA\u0BCD \u0BAA\u0BC6\u0BB1\u0BC1\u0B99\u0BCD\u0B95\u0BB3\u0BCD." : "Get notified when new official vacancies are published.") + '</small></div><button class="secondary-btn" id="enable-push">' + (ta ? "\u0B87\u0BAF\u0B95\u0BCD\u0B95\u0BC1" : "Enable") + "</button></div>" : "";
      return pageHead(t("profile"), ta ? "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BAA\u0BAF\u0BA9\u0BCD\u0BAA\u0BBE\u0B9F\u0BCD\u0B9F\u0BC1 \u0BB5\u0BBF\u0BB0\u0BC1\u0BAA\u0BCD\u0BAA\u0B99\u0BCD\u0B95\u0BB3\u0BC8 \u0BA8\u0BBF\u0BB0\u0BCD\u0BB5\u0B95\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD." : "Manage your app preferences.") + '<section class="panel"><h2>' + (ta ? "\u0BB5\u0BBF\u0BB0\u0BC1\u0BAA\u0BCD\u0BAA\u0B99\u0BCD\u0B95\u0BB3\u0BCD" : "Preferences") + '</h2><div class="settings-row"><div><strong>' + t("language") + "</strong><small>" + (ta ? "\u0BAA\u0BAF\u0BA9\u0BCD\u0BAA\u0BBE\u0B9F\u0BCD\u0B9F\u0BBF\u0BA9\u0BCD \u0BAE\u0BCA\u0BB4\u0BBF\u0BAF\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0BB0\u0BCD\u0BB5\u0BC1 \u0B9A\u0BC6\u0BAF\u0BCD\u0BAF\u0BB5\u0BC1\u0BAE\u0BCD." : "Choose your app language.") + '</small></div><button class="secondary-btn" id="lang-toggle">' + (state.lang === "en" ? "\u0BA4\u0BAE\u0BBF\u0BB4\u0BCD" : "English") + '</button></div><div class="settings-row"><div><strong>' + (ta ? "\u0BA4\u0BCB\u0BB1\u0BCD\u0BB1\u0BAE\u0BCD" : "Appearance") + "</strong><small>" + (ta ? "Light, Dark \u0B85\u0BB2\u0BCD\u0BB2\u0BA4\u0BC1 \u0B9A\u0BBE\u0BA4\u0BA9 \u0B85\u0BAE\u0BC8\u0BAA\u0BCD\u0BAA\u0BC1." : "Light, dark or follow your device.") + '</small></div><select id="theme-select"><option value="system">' + t("system") + '</option><option value="light">' + t("light") + '</option><option value="dark">' + t("dark") + '</option></select></div></section><section class="panel"><h2>' + (ta ? "\u0B95\u0BBE\u0BAA\u0BCD\u0BAA\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BB0\u0BA4\u0BBF" : "Backup & restore") + '</h2><p class="muted">' + (ta ? "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0B9A\u0BC7\u0BAE\u0BBF\u0BA4\u0BCD\u0BA4 \u0BB5\u0BC7\u0BB2\u0BC8\u0B95\u0BB3\u0BCD \u0BAE\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BCD \u0BB5\u0BBF\u0BA3\u0BCD\u0BA3\u0BAA\u0BCD\u0BAA\u0B95\u0BCD \u0B95\u0BA3\u0BCD\u0B95\u0BBE\u0BA3\u0BBF\u0BAA\u0BCD\u0BAA\u0BC8 \u0B95\u0BBE\u0BAA\u0BCD\u0BAA\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BB0\u0BA4\u0BBF \u0B8E\u0B9F\u0BC1\u0B95\u0BCD\u0B95\u0BB2\u0BBE\u0BAE\u0BCD." : "Back up or restore your saved jobs and application tracker on this device.") + '</p><div class="settings-row"><div><strong>' + (ta ? "\u0B95\u0BBE\u0BAA\u0BCD\u0BAA\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BB0\u0BA4\u0BBF \u0B8F\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BA4\u0BBF" : "Export backup") + "</strong><small>" + (ta ? "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BA4\u0BA9\u0BBF\u0BAA\u0BCD\u0BAA\u0B9F\u0BCD\u0B9F \u0BA4\u0BB0\u0BB5\u0BC8 JSON \u0B95\u0BCB\u0BAA\u0BCD\u0BAA\u0BBE\u0B95 \u0B9A\u0BC7\u0BAE\u0BBF\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD." : "Save your personal data as a JSON file.") + '</small></div><button class="secondary-btn" id="export-data">' + t("export") + '</button></div><div class="settings-row"><div><strong>' + (ta ? "\u0B95\u0BBE\u0BAA\u0BCD\u0BAA\u0BC1\u0BAA\u0BCD\u0BAA\u0BBF\u0BB0\u0BA4\u0BBF \u0BAE\u0BC0\u0B9F\u0BCD\u0B9F\u0BAE\u0BC8" : "Restore backup") + "</strong><small>" + (ta ? "\u0BAE\u0BC1\u0BA9\u0BCD\u0BAA\u0BC1 \u0B8F\u0BB1\u0BCD\u0BB1\u0BC1\u0BAE\u0BA4\u0BBF \u0B9A\u0BC6\u0BAF\u0BCD\u0BA4 \u0B95\u0BCB\u0BAA\u0BCD\u0BAA\u0BC8\u0BA4\u0BCD \u0BA4\u0BC7\u0BB0\u0BCD\u0BA8\u0BCD\u0BA4\u0BC6\u0B9F\u0BC1\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD." : "Choose a previously exported backup file.") + '</small></div><input type="file" id="import-data" accept="application/json"></div></section>' + (push ? '<section class="panel"><h2>' + t("notifications") + "</h2>" + push + "</section>" : "") + '<section class="panel"><h2>' + (ta ? "\u0BA8\u0BBF\u0BB0\u0BCD\u0BB5\u0BBE\u0B95\u0BAE\u0BCD" : "Admin tools") + '</h2><p class="muted">' + (ta ? "\u0B85\u0BA4\u0BBF\u0B95\u0BBE\u0BB0\u0BAA\u0BCD\u0BAA\u0BC2\u0BB0\u0BCD\u0BB5 \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 URL-\u0B90 \u0B9A\u0BAE\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BBF\u0BA4\u0BCD\u0BA4\u0BC1 AI draft \u0B89\u0BB0\u0BC1\u0BB5\u0BBE\u0B95\u0BCD\u0B95\u0BB5\u0BC1\u0BAE\u0BCD." : "Submit an official recruitment URL and generate an AI review draft.") + '</p><a class="primary-btn" href="./admin.html">' + (ta ? "\u0BB5\u0BC7\u0BB2\u0BC8 URL \u0B9A\u0BAE\u0BB0\u0BCD\u0BAA\u0BCD\u0BAA\u0BBF" : "Submit job URL") + ' \u2197</a></section><p class="muted" style="text-align:center;font-size:12px">EXAM PULSE \xB7 ' + (ta ? "\u0B89\u0B99\u0BCD\u0B95\u0BB3\u0BCD \u0BB5\u0BC7\u0BB2\u0BC8\u0BB5\u0BBE\u0BAF\u0BCD\u0BAA\u0BCD\u0BAA\u0BC1 \u0BA4\u0BC1\u0BA3\u0BC8" : "Your recruitment companion") + '</p><p class="muted" style="text-align:center;font-size:12px"><a href="./privacy.html">Privacy policy</a> \xB7 <a href="https://github.com/mahaveerfamily1224-cpu/EXAM-PULSE/issues/new?title=Privacy%20request">Privacy contact</a></p>';
    }
    function assess(j, p) {
      if (!p) return { status: "review", reasons: [t("noProfile")] };
      const reasons = [];
      let uncertain = false;
      if (j.region && p.region === "TN" && j.region !== "TN" && j.region !== "IN") reasons.push("Region preference does not match.");
      const ranks = { "10th pass": 1, "12th pass": 2, "diploma": 3, "graduate": 4, "postgraduate": 5, "phd": 6 };
      const required = String(j.qualification_level || j.qualification_summary || "").toLowerCase();
      const actual = String(p.qualification || "").toLowerCase();
      const reqRank = Object.entries(ranks).find(([k]) => required.includes(k))?.[1];
      const actualRank = ranks[actual];
      if (reqRank && actualRank) {
        if (actualRank < reqRank) reasons.push("Recorded education level is below the stated minimum.");
      } else uncertain = true;
      if (j.discipline_required) {
        if (!p.discipline) uncertain = true;
        else if (!String(p.discipline).toLowerCase().includes(String(j.discipline_required).toLowerCase())) uncertain = true;
      }
      if (j.age_min != null || j.age_max != null) {
        const age = ageOn(p.dob, j.age_cutoff_date || j.notification_date);
        if (age == null) uncertain = true;
        else if (j.age_min != null && age < j.age_min || j.age_max != null && age > j.age_max) uncertain = true;
        if (p.category && p.category !== "General" && j.age_relaxation_by_category) uncertain = true;
      } else uncertain = true;
      if (j.category_restrictions) uncertain = true;
      if (reasons.length) return { status: "no", reasons };
      return { status: uncertain ? "review" : "yes", reasons: uncertain ? ["Some notification-specific rules or relaxations need manual review."] : ["Recorded minimum criteria appear to match."] };
    }
    function runMatch() {
      const box = document.getElementById("match-results");
      if (!box) return;
      if (!state.profile) {
        box.innerHTML = "<p>" + t("noProfile") + "</p>";
        return;
      }
      const matches = state.jobs.map((j) => ({ j, r: assess(j, state.profile) })).sort((a, b) => ({ yes: 0, review: 1, no: 2 })[a.r.status] - { yes: 0, review: 1, no: 2 }[b.r.status]);
      box.innerHTML = "<h3>" + t("match") + "</h3>" + matches.map(({ j, r }) => '<div class="match-card"><strong>' + esc(jobTitle(j)) + '</strong><span class="chip ' + (r.status === "yes" ? "teal" : r.status === "no" ? "amber" : "") + '">' + (r.status === "yes" ? t("potential") : r.status === "no" ? t("notEligible") : t("reviewRequired")) + "</span><small>" + t("reason") + ": " + esc(r.reasons.join(" ")) + '</small><button class="text-link" data-detail="' + esc(j.id) + '">' + t("details") + " \u2192</button></div>").join("") + '<p class="stat-note">' + t("disclaimer") + "</p>";
      wireCards();
    }
    function go(p) {
      const previous = state.page;
      state.page = p;
      document.querySelector(".sidebar")?.classList.remove("open");
      try {
        history.pushState({ page: p }, "", "#" + p);
      } catch {
      }
      render();
      window.scrollTo(0, 0);
    }
    try {
      history.replaceState({ page: state.page }, "", "#home");
    } catch {
    }
    window.addEventListener("popstate", (event) => {
      state.page = event.state?.page || "home";
      document.querySelector(".sidebar")?.classList.remove("open");
      render();
    });
    function localDay() {
      const d = /* @__PURE__ */ new Date();
      return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    }
    function checkDueReminders() {
      const today = localDay();
      (state.reminders || []).forEach((r) => {
        const target = /* @__PURE__ */ new Date(r.date + "T00:00:00");
        target.setDate(target.getDate() - Number(r.days));
        const due = target.getFullYear() + "-" + String(target.getMonth() + 1).padStart(2, "0") + "-" + String(target.getDate()).padStart(2, "0");
        if (due <= today && !r.notified) {
          r.notified = true;
          toast(r.title + " \u2014 " + t("reminderSet"));
          if ("Notification" in window && Notification.permission === "granted") new Notification("EXAM PULSE", { body: r.title + " deadline reminder" });
        }
      });
      persist();
    }
  }
});

// app/src/main.js
init_dist();

// node_modules/@capacitor/push-notifications/dist/esm/index.js
init_dist();
var PushNotifications = registerPlugin("PushNotifications", {});

// node_modules/@capacitor-community/fcm/dist/esm/index.js
init_dist();
var FCM2 = registerPlugin("FCM", {
  web: () => Promise.resolve().then(() => (init_web(), web_exports)).then((m) => new m.FCMWeb())
});

// app/src/firebase-config.js
window.EXAM_PULSE_FCM_ENABLED = false;

// app/src/recruitment-dates.mjs
var DATE_ONLY = /^\d{4}-\d{2}-\d{2}$/;
function localDate(value, endOfDay = false) {
  if (typeof value !== "string" || !DATE_ONLY.test(value)) return null;
  const date = /* @__PURE__ */ new Date(value + (endOfDay ? "T23:59:59.999" : "T00:00:00"));
  return Number.isNaN(date.getTime()) ? null : date;
}
function applicationState(job, now = /* @__PURE__ */ new Date()) {
  const end = localDate(job?.application_end || job?.last_date, true);
  if (end && now.getTime() > end.getTime()) return "closed";
  const start = localDate(job?.application_start || job?.application_start_date);
  if (start && now.getTime() < start.getTime()) return "upcoming";
  return "open";
}

// app/src/main.js
var ExamPulseSync = registerPlugin("ExamPulseSync");
window.ExamPulseSync = ExamPulseSync;
window.ExamPulseApplicationState = applicationState;
if (Capacitor.isNativePlatform()) {
  ExamPulseSync.scheduleBackgroundSync().catch((error) => console.warn("Background sync scheduling failed", error));
  if (window.EXAM_PULSE_FCM_ENABLED) {
    PushNotifications.addListener("registration", async () => {
      try {
        await FCM2.subscribeTo({ topic: "exam_pulse_all_users" });
        console.info("Subscribed to EXAM PULSE job alerts.");
      } catch (error) {
        console.warn("FCM topic subscription failed", error);
      }
    });
    PushNotifications.addListener("pushNotificationReceived", async () => {
      try {
        await ExamPulseSync.syncNow();
      } catch {
      }
      window.dispatchEvent(new Event("examPulseSyncRequested"));
    });
    PushNotifications.addListener("pushNotificationActionPerformed", async () => {
      try {
        await ExamPulseSync.syncNow();
      } catch {
      }
      window.dispatchEvent(new Event("examPulseSyncRequested"));
    });
    window.enableExamPulseNotifications = async () => {
      try {
        let permission = await PushNotifications.checkPermissions();
        if (permission.receive !== "granted") permission = await PushNotifications.requestPermissions();
        if (permission.receive !== "granted") {
          window.alert("Notifications are disabled. You can enable them in Android app settings.");
          return;
        }
        await PushNotifications.register();
        window.alert("EXAM PULSE job alerts enabled.");
      } catch (error) {
        console.error(error);
        window.alert("Could not enable notifications. Please check Firebase setup and try again.");
      }
    };
  }
}
try {
  await Promise.resolve().then(() => __toESM(require_app()));
} catch (error) {
  console.error("EXAM PULSE startup failed:", error);
  const root = document.getElementById("view");
  if (root) {
    root.innerHTML = '<section class="panel" role="alert"><h1>EXAM PULSE could not start</h1><p>The app encountered a startup error. Please close and reopen the app. If this continues, send the support team this error code:</p><code>APP_STARTUP_ERROR</code></section>';
  }
}
/*! Bundled license information:

@capacitor/core/dist/index.js:
  (*! Capacitor: https://capacitorjs.com/ - MIT License *)
*/

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'
import { AlertCircle } from 'lucide-vue-next'

const authStore = useAuthStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const errorMessage = ref('')
const isLoading = ref(false)

const login = async () => {
  if (!username.value || !password.value) {
    errorMessage.value = 'Please enter both username and password'
    return
  }

  try {
    isLoading.value = true
    errorMessage.value = ''

    const result = await authStore.login({
      username: username.value,
      password: password.value
    })

    if (result.success) {
      router.push('/')
    } else {
      errorMessage.value = result.error || 'Login failed. Please try again.'
    }
  } catch (error) {
    errorMessage.value = error.message || 'Login failed. Please try again.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="flex flex-col items-center justify-center p-4">
    <h2 class="text-2xl font-bold text-primary mb-4">Login</h2>

    <div v-if="errorMessage" class="alert alert-error mb-4 w-full py-2">
      <AlertCircle class="w-5 h-5" />
      <span>{{ errorMessage }}</span>
    </div>

    <form @submit.prevent="login" class="w-full">
      <div class="form-control w-full mb-3">
        <label class="label">
          <span class="label-text">Username</span>
        </label>
        <div class="input-group">
          <input
            v-model="username"
            type="text"
            placeholder="Enter your username"
            class="input input-bordered w-full"
            :disabled="isLoading"
          />
        </div>
      </div>

      <div class="form-control w-full mb-4">
        <label class="label">
          <span class="label-text">Password</span>
        </label>
        <div class="input-group">
          <input
            v-model="password"
            type="password"
            placeholder="Enter your password"
            class="input input-bordered w-full"
            :disabled="isLoading"
          />
        </div>
      </div>

      <button
        type="submit"
        class="btn btn-primary w-full"
        :class="{ 'loading': isLoading }"
        :disabled="isLoading"
      >
        {{ isLoading ? 'Logging in...' : 'Login' }}
      </button>
    </form>

    <div class="mt-4 text-center">
      <p>Don't have an account?</p>
      <router-link to="/register" class="link link-primary">Register now</router-link>
    </div>
  </div>
</template>

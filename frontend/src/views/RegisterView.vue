<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'
import { AlertCircle } from 'lucide-vue-next'

const authStore = useAuthStore()
const router = useRouter()

const username = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const errorMessage = ref('')
const isLoading = ref(false)

const register = async () => {
  // Basic form validation
  if (!username.value || !email.value || !password.value) {
    errorMessage.value = 'Please fill in all required fields'
    return
  }

  if (password.value !== confirmPassword.value) {
    errorMessage.value = 'Passwords do not match'
    return
  }

  if (password.value.length < 6) {
    errorMessage.value = 'Password must be at least 6 characters long'
    return
  }

  try {
    isLoading.value = true
    errorMessage.value = ''

    const result = await authStore.register({
      username: username.value,
      email: email.value,
      password: password.value
    })

    if (result.success) {
      router.push('/')
    } else {
      errorMessage.value = result.error || 'Registration failed. Please try again.'
    }
  } catch (error) {
    errorMessage.value = error.message || 'Registration failed. Please try again.'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="flex flex-col items-center justify-center p-4">
    <h2 class="text-2xl font-bold text-primary mb-4">Create Account</h2>

    <div v-if="errorMessage" class="alert alert-error mb-4 w-full py-2">
      <AlertCircle class="w-5 h-5" />
      <span>{{ errorMessage }}</span>
    </div>

    <form @submit.prevent="register" class="w-full">
      <div class="form-control w-full mb-3">
        <label class="label">
          <span class="label-text">Username</span>
        </label>
        <div class="input-group">
          <input
            v-model="username"
            type="text"
            placeholder="Choose a username"
            class="input input-bordered w-full"
            :disabled="isLoading"
          />
        </div>
      </div>

      <div class="form-control w-full mb-3">
        <label class="label">
          <span class="label-text">Email</span>
        </label>
        <div class="input-group">
          <input
            v-model="email"
            type="email"
            placeholder="Enter your email"
            class="input input-bordered w-full"
            :disabled="isLoading"
          />
        </div>
      </div>

      <div class="form-control w-full mb-3">
        <label class="label">
          <span class="label-text">Password</span>
        </label>
        <div class="input-group">
          <input
            v-model="password"
            type="password"
            placeholder="Create a password"
            class="input input-bordered w-full"
            :disabled="isLoading"
          />
        </div>
      </div>

      <div class="form-control w-full mb-4">
        <label class="label">
          <span class="label-text">Confirm Password</span>
        </label>
        <div class="input-group">
          <input
            v-model="confirmPassword"
            type="password"
            placeholder="Confirm your password"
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
        {{ isLoading ? 'Creating Account...' : 'Register' }}
      </button>
    </form>

    <div class="mt-4 text-center">
      <p>Already have an account?</p>
      <router-link to="/login" class="link link-primary">Login</router-link>
    </div>
  </div>
</template>

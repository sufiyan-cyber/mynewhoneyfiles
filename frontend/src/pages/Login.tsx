import React from 'react'
import { OAUTH_URL, api } from '../lib/api'
import { Button } from '../components/ui/Button'
import { Card, CardBody } from '../components/ui/Card'

export default function Login() {
  async function devLogin() {
    await api.devLogin()
    window.location.href = '/app'
  }
  return (
    <div className="container min-h-screen flex items-center justify-center">
      <Card className="p-8 max-w-md w-full text-center">
        <CardBody>
          <h1 className="text-2xl font-bold mb-2">LockBox</h1>
          <p className="text-slate-600 mb-6">Encrypted storage with built-in honey files</p>
          <div className="space-y-3">
            <a href={OAUTH_URL}>
              <Button className="w-full">Sign in with Google</Button>
            </a>
            <Button variant="outline" className="w-full" onClick={devLogin}>Login (Dev)</Button>
          </div>
          <p className="mt-6 text-xs text-slate-500">By continuing you agree to the Terms and Privacy Policy.</p>
        </CardBody>
      </Card>
    </div>
  )
}

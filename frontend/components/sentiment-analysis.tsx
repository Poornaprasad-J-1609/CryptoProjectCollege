"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Smile, Meh, Frown, Twitter, MessageSquare } from "lucide-react"

interface SentimentAnalysisProps {
  cryptoId: string
}

export default function SentimentAnalysis({ cryptoId }: SentimentAnalysisProps) {
  const [sentiment, setSentiment] = useState<{
    score: number
    positive: number
    neutral: number
    negative: number
    posts: any[]
  }>({
    score: 0,
    positive: 0,
    neutral: 0,
    negative: 0,
    posts: [],
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!cryptoId) return
    setLoading(true)
    fetch(`http://localhost:5000/api/crypto/sentiment?id=${cryptoId}`)
      .then(r => r.json())
      .then(data => { setSentiment(data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [cryptoId])

  const getSentimentIcon = () => {
    if (sentiment.score > 20) {
      return <Smile className="h-6 w-6 text-green-500" />
    } else if (sentiment.score < -20) {
      return <Frown className="h-6 w-6 text-red-500" />
    } else {
      return <Meh className="h-6 w-6 text-yellow-500" />
    }
  }

  const getSentimentText = () => {
    if (sentiment.score > 20) {
      return "Bullish"
    } else if (sentiment.score < -20) {
      return "Bearish"
    } else {
      return "Neutral"
    }
  }

  if (loading) {
    return (
      <Card className="bg-gray-900 border-gray-800">
        <CardHeader>
          <CardTitle>Social Sentiment</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="animate-pulse space-y-4">
            <div className="h-4 w-full bg-gray-800 rounded"></div>
            <div className="h-4 w-full bg-gray-800 rounded"></div>
            <div className="h-4 w-3/4 bg-gray-800 rounded"></div>
            <div className="space-y-2 mt-6">
              {[1, 2, 3].map((i) => (
                <div key={i} className="flex gap-3">
                  <div className="h-10 w-10 bg-gray-800 rounded-full"></div>
                  <div className="flex-1">
                    <div className="h-4 w-3/4 bg-gray-800 rounded"></div>
                    <div className="h-3 w-1/2 bg-gray-800 rounded mt-2"></div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="bg-gray-900 border-gray-800">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Social Sentiment</span>
          <div className="flex items-center gap-1">
            {getSentimentIcon()}
            <span
              className={
                sentiment.score > 20 ? "text-green-500" : sentiment.score < -20 ? "text-red-500" : "text-yellow-500"
              }
            >
              {getSentimentText()}
            </span>
          </div>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div>
            <div className="flex justify-between mb-1">
              <span className="text-sm text-green-500">Positive</span>
              <span className="text-sm">{sentiment.positive}%</span>
            </div>
            <Progress value={sentiment.positive} className="h-2 bg-gray-800" indicatorClassName="bg-green-500" />
          </div>
          <div>
            <div className="flex justify-between mb-1">
              <span className="text-sm text-yellow-500">Neutral</span>
              <span className="text-sm">{sentiment.neutral}%</span>
            </div>
            <Progress value={sentiment.neutral} className="h-2 bg-gray-800" indicatorClassName="bg-yellow-500" />
          </div>
          <div>
            <div className="flex justify-between mb-1">
              <span className="text-sm text-red-500">Negative</span>
              <span className="text-sm">{sentiment.negative}%</span>
            </div>
            <Progress value={sentiment.negative} className="h-2 bg-gray-800" indicatorClassName="bg-red-500" />
          </div>
        </div>

        <div className="mt-6 space-y-4">
          <h4 className="text-sm font-medium">Recent Social Media Posts</h4>
          {sentiment.posts.map((post, index) => (
            <div key={index} className="flex gap-3 border-t border-gray-800 pt-3">
              {post.platform === "Twitter" ? (
                <Twitter className="h-5 w-5 text-blue-400" />
              ) : (
                <MessageSquare className="h-5 w-5 text-orange-400" />
              )}
              <div>
                <p className="text-sm">{post.content}</p>
                <p className="text-xs text-gray-400 mt-1">
                  @{post.user} · {post.time}
                </p>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}

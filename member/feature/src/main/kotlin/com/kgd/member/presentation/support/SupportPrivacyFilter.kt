package com.kgd.member.presentation.support

import jakarta.servlet.FilterChain
import jakarta.servlet.http.HttpServletRequest
import jakarta.servlet.http.HttpServletResponse
import org.springframework.stereotype.Component
import org.springframework.web.filter.OncePerRequestFilter

@Component
class SupportPrivacyFilter : OncePerRequestFilter() {
    override fun shouldNotFilter(request: HttpServletRequest) =
        !request.requestURI.startsWith("/api/v1/support") && !request.requestURI.startsWith("/api/v1/admin/support") &&
            !request.requestURI.startsWith("/internal/support")

    override fun doFilterInternal(
        request: HttpServletRequest,
        response: HttpServletResponse,
        chain: FilterChain,
    ) {
        response.setHeader("Cache-Control", "no-store, private")
        response.setHeader("Pragma", "no-cache")
        if (request.contentLengthLong > 65536 || request.getHeader("Transfer-Encoding") != null || request.queryString != null) {
            response.status = 400
            return
        }
        chain.doFilter(request, response)
    }
}

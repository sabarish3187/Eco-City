package com.ecoquestra.service;
import com.ecoquestra.dto.AuthDtos.*; import com.ecoquestra.entity.AppUser; import com.ecoquestra.repository.UserRepository; import com.ecoquestra.security.JwtService; import org.springframework.security.crypto.password.PasswordEncoder; import org.springframework.stereotype.Service;
@Service public class AuthService {
 private final UserRepository users;private final PasswordEncoder encoder;private final JwtService jwt;
 public AuthService(UserRepository u,PasswordEncoder e,JwtService j){users=u;encoder=e;jwt=j;}
 public AuthResponse register(Register r){if(r.name()==null||r.email()==null||r.password()==null||r.password().length()<8)throw new IllegalArgumentException("Name, email and password (8+ characters) are required");if(users.findByEmail(r.email().toLowerCase()).isPresent())throw new IllegalArgumentException("Email already registered");AppUser u=users.save(new AppUser(r.name(),r.email().toLowerCase(),encoder.encode(r.password()),AppUser.Role.CITIZEN));return response(u);}
 public AuthResponse login(Login r){AppUser u=users.findByEmail(r.email().toLowerCase()).orElseThrow(()->new IllegalArgumentException("Invalid email or password"));if(!encoder.matches(r.password(),u.passwordHash))throw new IllegalArgumentException("Invalid email or password");return response(u);}
 public AppUser current(String email){return users.findByEmail(email).orElseThrow();}
 private AuthResponse response(AppUser u){return new AuthResponse(jwt.generate(u.email),new UserView(u.id,u.name,u.email,u.role.name()));}
}
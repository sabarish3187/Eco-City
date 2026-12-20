package com.ecoquestra.controller;
import com.ecoquestra.entity.*;import com.ecoquestra.repository.*;import org.springframework.web.bind.annotation.*;import org.springframework.security.core.Authentication;import java.util.*;
@RestController @RequestMapping("/api/tasks") public class TaskController{
 private final TaskRepository tasks;private final UserRepository users;public TaskController(TaskRepository t,UserRepository u){tasks=t;users=u;}
 public record StatusRequest(String status){}
 @PatchMapping("/{id}/status")public CleanupTask status(@PathVariable Long id,@RequestBody StatusRequest req,Authentication auth){var t=tasks.findById(id).orElseThrow();var actor=users.findByEmail(auth.getName()).orElseThrow();if(actor.role==AppUser.Role.TEAM&&!t.assignedTeam.id.equals(actor.id))throw new org.springframework.security.access.AccessDeniedException("Not your assigned task");if(!List.of("ASSIGNED","IN_PROGRESS","AWAITING_VERIFICATION").contains(req.status()))throw new IllegalArgumentException("Invalid status");t.status=req.status();t.report.status=req.status().equals("IN_PROGRESS")?"IN_PROGRESS":"REPORTED";return tasks.save(t);}
}
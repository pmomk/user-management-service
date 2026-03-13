1.
POST /auth/register - 201 - 0.344s - ID: 60a406fb-561d-4c59-bbd4-9d0241347979
INFO:     127.0.0.1:55957 - "POST /auth/register HTTP/1.1" 201 Created
📧 Sending welcome email to John Doe <john@example.com>
✅ Welcome email sent to john@example.com
2026-03-10 10:48:20,695 INFO sqlalchemy.engine.Engine ROLLBACK



2.
omkarmagadum@omkarmagadum-TH9V57G9QN Python_Course % curl -X POST http://localhost:8000/auth/login \
  -F "username=john@example.com" \
  -F "password=SecurePass123"
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJqb2huQGV4YW1wbGUuY29tIiwicm9sZSI6InVzZXIiLCJ1c2VyX2lkIjoxLCJleHAiOjE3NzMxMjE5ODV9.amGnD-Jao-R6cL7hGuEy39P4YHvSGJ_F7-rYEC4KH0A","token_type":"bearer"}% 


3.
omkarmagadum@omkarmagadum-TH9V57G9QN Python_Course % TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJqb2huQGV4YW1wbGUuY29tIiwicm9sZSI6InVzZXIiLCJ1c2VyX2lkIjoxLCJleHAiOjE3NzMxMjE5ODV9.amGnD-Jao-R6cL7hGuEy39P4YHvSGJ_F7-rYEC4KH0A" 
curl -i http://localhost:8000/auth/me -H "Authorization: Bearer $TOKEN"
HTTP/1.1 200 OK
date: Tue, 10 Mar 2026 05:27:40 GMT
server: uvicorn
content-length: 151
content-type: application/json
x-request-id: 4d00d269-f9cc-482a-a2a7-73a2d0b8fa21
x-process-time: 0.001968


4.
curl -i http://localhost:8000/auth/me -H "Authorization: Bearer $TOKEN"
HTTP/1.1 401 Unauthorized
date: Tue, 10 Mar 2026 05:25:34 GMT
server: uvicorn
www-authenticate: Bearer
content-length: 43


5.
mkarmagadum@omkarmagadum-TH9V57G9QN Python_Course % curl -i -X DELETE http://localhost:8000/api/v1/users/2 \
  -H "Authorization: Bearer $USER_TOKEN"
HTTP/1.1 403 Forbidden
date: Tue, 10 Mar 2026 05:34:56 GMT
server: uvicorn
content-length: 27
content-type: application/json


6.
omkarmagadum@omkarmagadum-TH9V57G9QN Python % curl -i -X PUT http://localhost:8000/api/v1/users/1 \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Updated"
  }'
HTTP/1.1 200 OK
date: Tue, 10 Mar 2026 06:04:10 GMT
server: uvicorn
content-length: 155
content-type: application/json
x-request-id: 6c6adcb3-b2f8-41b8-b00f-c9686774ab83
x-process-time: 0.005875

{"id":1,"name":"John Updated","email":"john@example.com","role":"user","created_at":"2026-03-10T06:02:11.298428","updated_at":"2026-03-10T06:04:11.717057"}%       
omkarmagadum@omkarmagadum-TH9V57G9QN Python % 


7.
url -i http://localhost:8000/auth/me -H "Authorization: Bearer $TOKEN"
HTTP/1.1 200 OK
date: Tue, 10 Mar 2026 05:27:40 GMT
server: uvicorn
content-length: 151
content-type: application/json
x-request-id: 4d00d269-f9cc-482a-a2a7-73a2d0b8fa21
x-process-time: 0.001968

8.
GET /auth/me - 200 - 0.002s - ID: 4d00d269-f9cc-482a-a2a7-73a2d0b8fa21
INFO:     127.0.0.1:56121 - "GET /auth/me HTTP/1.1" 200 OK
2026-03-10 10:57:40,831 INFO sqlalchemy.engine.Engine ROLLBACK
2026-03-10 10:59:05,271 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-03-10 10:59:05,271 INFO sqlalchemy.engine.Engine SELECT users.id AS users_id, users.name AS users_name, users.email AS users_email, users.password_hash AS users_password_hash, users.role AS users_role, users.created_at AS users_created_at, users.updated_at AS users_updated_at 
FROM users 
WHERE users.email = ?
 LIMIT ? OFFSET ?
2026-03-10 10:59:05,271 INFO sqlalchemy.engine.Engine [cached since 645.9s ago] ('john@example.com', 1, 0)
POST /auth/login - 200 - 0.304s - ID: a793e713-03aa-4e75-ae8d-caf28944f029
INFO:     127.0.0.1:56136 - "POST /auth/login HTTP/1.1" 200 OK
2026-03-10 10:59:05,574 INFO sqlalchemy.engine.Engine ROLLBACK
2026-03-10 10:59:46,365 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-03-10 10:59:46,365 INFO sqlalchemy.engine.Engine SELECT users.id AS users_id, users.name AS users_name, users.email AS users_email, users.password_hash AS users_password_hash, users.role AS users_role, users.created_at AS users_created_at, users.updated_at AS users_updated_at 
FROM users 
WHERE users.email = ?
 LIMIT ? OFFSET ?
2026-03-10 10:59:46,365 INFO sqlalchemy.engine.Engine [cached since 687s ago] ('admin@example.com', 1, 0)
2026-03-10 10:59:46,365 INFO sqlalchemy.engine.Engine ROLLBACK
POST /auth/login - 401 - 0.002s - ID: 0d3984c1-9fdb-492c-a0c7-29bcacf6c780
INFO:     127.0.0.1:56149 - "POST /auth/login HTTP/1.1" 401 Unauthorized
2026-03-10 11:01:46,926 INFO sqlalchemy.engine.Engine BEGIN (implicit)
2026-03-10 11:01:46,926 INFO sqlalchemy.engine.Engine SELECT users.id AS users_id, users.name AS users_name, users.email AS users_email, users.password_hash AS users_password_hash, users.role AS users_role, users.created_at AS users_created_at, users.updated_at AS users_updated_at 
FROM users 
WHERE users.email = ?
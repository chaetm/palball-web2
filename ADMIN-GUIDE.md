# PALBALL 사이트 관리 가이드

작업물은 **사이트주소/admin/** 에서 추가·수정·삭제합니다. 저장하면 1~2분 뒤 사이트에 반영돼요.

```
admin/            관리자 화면 (Sveltia CMS) — config.yml 에 입력 항목 정의
content/works/    작업물 1개 = 파일 1개 (관리자 화면이 여기에 저장)
content/categories.json   분류 목록
content/data.js   ↑ 둘을 묶은 파일. 자동 생성되니 직접 고치지 않기
uploads/          관리자 화면에서 올린 이미지·영상
scripts/build_content.py  data.js 를 만드는 스크립트
.github/workflows/deploy.yml  저장될 때마다 자동 배포
```

---

## 처음 한 번만: 연결하기

### 1. GitHub 저장소 만들고 올리기
1. github.com → New repository → 이름 정하기 (예: `palball`) → Create
2. 이 폴더 전체를 그 저장소에 올리기 (GitHub Desktop: File → Add Local Repository → Publish)

> 참고: `projects/` 안의 원본 파일(큰 PNG 등)도 같이 올라가요. 사이트에 쓰지 않는 원본은 빼고 올려도 됩니다.
> 사이트가 쓰는 건 `projects/*/web/` 폴더와 `projects/폐급 조립 설명서/*.mp4` 예요.

### 2. 저장소 이름 적기
`admin/config.yml` 맨 위의 `repo: chaetm/palball` 을 실제 `계정/저장소` 이름으로 바꾸기.

### 3. 자동 배포 켜기
저장소 → **Settings → Pages → Build and deployment → Source: GitHub Actions**
→ 저장소의 **Actions** 탭에서 "Deploy site" 가 초록색 ✓ 이 되면 사이트가 열려요.

### 4. 관리자 로그인 키 만들기
1. GitHub → 오른쪽 위 프로필 → **Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**
2. Repository access: **Only select repositories** → 이 저장소만 선택
3. Permissions → Repository permissions → **Contents: Read and write**
4. 만료일 정하고 Generate → 나온 키(`github_pat_...`) 복사
5. `사이트주소/admin/` 접속 → **Sign In Using Access Token** → 키 붙여넣기

이 브라우저에서는 로그인이 유지돼요. 다른 컴퓨터에서는 같은 키로 로그인하거나 새 키를 만들면 됩니다.
**키는 비밀번호와 같으니 다른 사람에게 보여주지 마세요.** 잃어버렸으면 GitHub에서 그 키를 삭제하고 새로 만들면 돼요.

---

## 평소 사용법

| 하고 싶은 것 | 방법 |
|---|---|
| 새 작업물 추가 | 작업물 → **New** → 항목 채우기 → Save |
| 수정 | 작업물 목록에서 클릭 → 고치기 → Save |
| 잠시 숨기기 | **비공개** 켜고 Save (삭제하지 않고 내릴 수 있어요) |
| 삭제 | 작업물 열기 → 오른쪽 위 메뉴 → Delete |
| 순서 바꾸기 | **작업 시기**가 최신일수록 앞. 같은 달이면 **같은 달 안에서 순서** 숫자가 작은 게 앞 |
| 분류 추가·이름 변경 | 설정 → 분류 목록 |
| 상세 이미지 순서 | 상세 이미지·영상 목록에서 끌어서 이동 |

- 사진은 올릴 때 자동으로 웹용 WebP(최대 2560px)로 줄여서 저장돼요.
- 영상은 그대로 올라가니 **미리 mp4로 압축**해서 올려주세요 (파일당 50MB 이하, 가능하면 10MB 안팎).
- 썸네일 비율은 썸네일 이미지 비율을 그대로 따라가요. 따로 입력할 필요 없어요.
- 저장 후 반영 상황은 저장소의 **Actions** 탭에서 볼 수 있어요. 빨간 ✗ 가 뜨면 눌러서 오류 메시지를 확인하세요 (보통 비어 있는 필수 항목 때문).

---

## 내 컴퓨터에서 미리 보기 (VS Code)

관리자 화면에서 저장한 내용은 GitHub에 있으니, 먼저 최신 내용을 받아오세요 (GitHub Desktop: Fetch/Pull).
그다음 이 폴더에서 터미널에 아래를 실행하면 `content/data.js` 가 새로 만들어지고 `index.html` 로 확인할 수 있어요.

```
python3 scripts/build_content.py
```

VS Code에서 직접 `content/works/` 파일을 고쳐서 올려도 똑같이 반영돼요.
